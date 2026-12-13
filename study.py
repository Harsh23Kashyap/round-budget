"""Finite calibration schedule study. Probability vectors are ordered by bit-coded state."""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parent
STATES=np.arange(64)
BITS=((STATES[:,None]>>np.arange(6))&1).astype(int)


def compositions(k):
    return [tuple(b-a for a,b in zip((0,)+cuts,cuts+(6,))) for cuts in itertools.combinations(range(1,6),k-1)]


def conditional_losses(case):
    p=np.array(case['probabilities']);samples=case['calibration_samples']
    population=[[] for _ in range(6)];cal32=[[] for _ in range(6)];cal256=[[] for _ in range(6)]
    exact=[[] for _ in range(6)]
    for mask in range(63):
        a=mask.bit_count();mix=case['oracle_uniform_mix'][a]
        targets=[i for i in range(6) if not (mask>>i)&1]
        losses=np.zeros(64);true_losses=np.zeros(64)
        for state in range(64):
            consistent=(STATES&mask)==(state&mask);den=p[consistent].sum()
            for i in targets:
                one=p[consistent & (BITS[:,i]==1)].sum()/den
                truth=one if BITS[state,i] else 1-one
                approximate=(1-mix)*truth+mix*.5
                losses[state]-=math.log(approximate)/len(targets)
                true_losses[state]-=math.log(truth)/len(targets)
        population[a].append(float(p@losses));exact[a].append(float(p@true_losses))
        cal32[a].append(float(np.mean(losses[samples[:32]])));cal256[a].append(float(np.mean(losses[samples])))
    return {name:[float(np.mean(v)) for v in values] for name,values in [('population',population),('exact',exact),('cal32',cal32),('cal256',cal256)]}


def loss(schedule,curve):
    visible=0;total=0.
    for size in schedule:total+=size*curve[visible];visible+=size
    assert visible==6
    return total


def optimize(curve,k):
    # Positive blocks; cumulative boundary6 is the explicit terminal sentinel.
    dp={(0,0):(0.,())}
    for rounds in range(1,k+1):
        for end in range(rounds,7):
            candidates=[]
            for start in range(rounds-1,end):
                if (rounds-1,start) in dp:
                    cost,path=dp[rounds-1,start];candidates.append((cost+(end-start)*curve[start],path+(end-start,)))
            if candidates:dp[rounds,end]=min(candidates,key=lambda x:(round(x[0],12),x[1]))
    return dp[k,6][1]


def geometric_family(k):
    schedules=set()
    for lam in [-2,-1,0,1,2]:
        weight=np.exp(lam*np.linspace(-1,1,k));quota=(6-k)*weight/weight.sum();extra=np.floor(quota).astype(int)
        order=sorted(range(k),key=lambda i:(-(quota[i]-extra[i]),i))
        for i in order[:6-k-int(extra.sum())]:extra[i]+=1
        schedules.add(tuple(int(x)+1 for x in extra))
    return sorted(schedules)


def evaluate_case(case):
    curves=conditional_losses(case);p=np.array(case['probabilities']);entropy=float(-sum(p*np.log(p)))
    rows=[];all_costs=[]
    for k in [2,3,4]:
        options=compositions(k);family=geometric_family(k)
        uniform=tuple(6//k+(i<6%k) for i in range(k))
        picks={'uniform':uniform,'sampling_oracle':optimize(curves['exact'],k),'approximate_oracle':optimize(curves['population'],k)}
        for size in [32,256]:
            key='cal'+str(size);picks['candidate_'+str(size)]=optimize(curves[key],k)
            picks['tuned_simple_'+str(size)]=min(family,key=lambda s:(round(loss(s,curves[key]),12),s))
        for schedule in options:
            all_costs.append({'rounds':k,'schedule':schedule,'expected_approximate_kl':loss(schedule,curves['population'])-entropy,'expected_exact_kl':loss(schedule,curves['exact'])-entropy})
        for name,schedule in picks.items():
            sampling=loss(schedule,curves['exact'])-entropy
            total=loss(schedule,curves['population'])-entropy
            assert total>=sampling-1e-12 and sampling>=-1e-12
            rows.append({'policy':name,'rounds':k,'schedule':schedule,'sampling_kl':max(0,sampling),'conditional_error':max(0,total-sampling),'expected_approximate_kl':max(0,total),'offline_vector_queries':(32 if name.endswith('_32') else 256)*63 if name.startswith(('candidate','tuned_simple')) else 0,'knowledge':'true distribution and oracle' if name.endswith('oracle') else 'calibration sample' if name.startswith(('candidate','tuned_simple')) else 'fixed schedule'})
    return {'id':case['id'],'family':case['family'],'entropy':entropy,'curves':curves,'rows':rows,'all_schedule_costs':all_costs}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('output',type=Path);args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    for name,digest in json.loads((ROOT/'FREEZE.json').read_text())['files'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    cohort=json.loads((ROOT/'cohort.json').read_text());records=[]
    for case in cohort['cases']:
        result=evaluate_case(case);records.append(result);(args.output/(case['id']+'.json')).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    reductions=[]
    for result in records:
        paired=[]
        for k in [2,3,4]:
            a=next(r for r in result['rows'] if r['policy']=='candidate_256' and r['rounds']==k)
            b=next(r for r in result['rows'] if r['policy']=='tuned_simple_256' and r['rounds']==k)
            paired.append(b['expected_approximate_kl']-a['expected_approximate_kl'])
        reductions.append(float(np.mean(paired)))
    rng=np.random.RandomState(90799);boot=np.mean(rng.choice(reductions,size=(2000,32),replace=True),axis=1)
    summary={'complete':True,'cases':32,'policy_rows':sum(len(r['rows']) for r in records),'all_schedule_rows':sum(len(r['all_schedule_costs']) for r in records),'primary_mean_kl_reduction_nats':float(np.mean(reductions)),'conditional_case_bootstrap_95':np.quantile(boot,[.025,.975]).tolist(),'case_wins':sum(x>1e-12 for x in reductions),'case_losses':sum(x< -1e-12 for x in reductions),'case_ties':sum(abs(x)<=1e-12 for x in reductions),'paired_case_reductions':reductions,'offline_primary_vector_queries_per_case':16128,'model_calls':0}
    (args.output/'summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in summary.items() if k!='paired_case_reductions'}))


if __name__=='__main__':main()
