"""Reconstruct sampler distributions over every ordered partition independently."""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parent
STATES=np.arange(64)


def partitions(remaining,sizes):
    if len(sizes)==1:
        yield (remaining,);return
    indices=[i for i in range(6) if remaining&(1<<i)]
    for subset in itertools.combinations(indices,sizes[0]):
        mask=sum(1<<i for i in subset)
        for tail in partitions(remaining^mask,sizes[1:]):yield (mask,)+tail


def fixtures():
    # Correlated two-bit distribution, exact vs deliberately diluted second conditional.
    p=np.array([.4,.1,.1,.4]);independent=np.full(4,.25)
    q=np.array([.325,.175,.175,.325])
    entropy=-sum(p*np.log(p));one=sum(p*np.log(p/independent));learned=sum(p*np.log(p/q))
    assert abs(one-(math.log(4)-entropy))<1e-12 and learned>0
    conditional_error=.8*math.log(.8/.65)+.2*math.log(.2/.35)
    assert abs(learned-conditional_error)<1e-12
    assert len(list(partitions(63,(2,2,2))))==90
    print('Known-answer one-block KL, approximate-minus-exact sign and partition count pass.')


def oracle_log_probabilities(case):
    p=np.asarray(case['probabilities']);logs={}
    for mask in range(63):
        e=case['oracle_uniform_mix'][mask.bit_count()]
        for i in range(6):
            if mask&(1<<i):continue
            probabilities=[]
            for state in range(64):
                indices=[y for y in range(64) if y&mask==state&mask]
                total=sum(p[y] for y in indices)
                matching=sum(p[y] for y in indices if (y>>i)&1==(state>>i)&1)
                probabilities.append((1-e)*matching/total+e/2)
            logs[mask,i]=np.log(probabilities)
    return logs


def schedules(k):
    for choices in itertools.product(range(1,7),repeat=k):
        if sum(choices)==6:yield choices


def main():
    parser=argparse.ArgumentParser();parser.add_argument('directory',type=Path,nargs='?');args=parser.parse_args();fixtures()
    if args.directory is None:return
    for name,digest in json.loads((ROOT/'FREEZE.json').read_text())['files'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    cohort=json.loads((ROOT/'cohort.json').read_text());checked_partitions=0;checked_schedules=0;reductions=[]
    for case in cohort['cases']:
        record=json.loads((args.directory/(case['id']+'.json')).read_text());p=np.asarray(case['probabilities']);assert len(p)==64 and min(p)>0 and abs(sum(p)-1)<1e-12
        logs=oracle_log_probabilities(case)
        cross=[[] for _ in range(6)];short=[[] for _ in range(6)];long=[[] for _ in range(6)];entropies=[[] for _ in range(7)]
        for mask in range(64):
            a=mask.bit_count();marginal={}
            for state,value in enumerate(p):marginal[state&mask]=marginal.get(state&mask,0)+value
            entropies[a].append(-sum(v*math.log(v) for v in marginal.values()))
            if a==6:continue
            per_sample=-np.mean([logs[mask,i] for i in range(6) if not mask&(1<<i)],axis=0)
            cross[a].append(float(p@per_sample));short[a].append(float(np.mean(per_sample[case['calibration_samples'][:32]])));long[a].append(float(np.mean(per_sample[case['calibration_samples']])))
        h=[sum(v)/len(v) for v in entropies];exact=[h[i+1]-h[i] for i in range(6)]
        curves={'population':[sum(v)/len(v) for v in cross],'cal32':[sum(v)/len(v) for v in short],'cal256':[sum(v)/len(v) for v in long],'exact':exact}
        for name,curve in curves.items():assert np.max(np.abs(np.array(curve)-record['curves'][name]))<1e-12,name
        z=[h[1]+h[j]-h[j+1] for j in range(6)];assert all(z[i+1]>=z[i]-1e-12 for i in range(5))
        direct={}
        for item in record['all_schedule_costs']:
            schedule=tuple(item['schedule']);divergences=[]
            for grouping in partitions(63,schedule):
                visible=0;log_probability=np.zeros(64)
                for block in grouping:
                    for i in range(6):
                        if block&(1<<i):log_probability+=logs[visible,i]
                    visible|=block
                assert abs(np.exp(log_probability).sum()-1)<1e-10
                divergences.append(float(p@(np.log(p)-log_probability)));checked_partitions+=1
            actual=sum(divergences)/len(divergences);direct[schedule]=actual;assert abs(actual-item['expected_approximate_kl'])<1e-10
            pos=0;riemann=0
            for size in schedule:riemann+=sum(z[pos:pos+size])-size*z[pos];pos+=size
            assert abs(riemann-item['expected_exact_kl'])<1e-10
            checked_schedules+=1
        def cost(schedule,curve):
            boundary=0;total=0
            for size in schedule:total+=size*curve[boundary];boundary+=size
            return total
        paired=[]
        for k in [2,3,4]:
            rows=[r for r in record['rows'] if r['rounds']==k];byname={r['policy']:r for r in rows}
            for r in rows:
                schedule=tuple(r['schedule']);assert abs(direct[schedule]-r['expected_approximate_kl'])<1e-10
                assert abs(r['sampling_kl']+r['conditional_error']-r['expected_approximate_kl'])<1e-12
            for size in [32,256]:
                curve=curves['cal'+str(size)];expected=min(schedules(k),key=lambda s:(round(cost(s,curve),12),s))
                assert tuple(byname['candidate_'+str(size)]['schedule'])==expected
                simple=set()
                for tilt in [-2,-1,0,1,2]:
                    weights=[math.exp(tilt*(-1+2*i/(k-1))) for i in range(k)]
                    quotas=[(6-k)*w/sum(weights) for w in weights];extra=[math.floor(v) for v in quotas]
                    order=sorted(range(k),key=lambda i:(-(quotas[i]-extra[i]),i))
                    for i in order[:6-k-sum(extra)]:extra[i]+=1
                    simple.add(tuple(v+1 for v in extra))
                expected_simple=min(simple,key=lambda s:(round(cost(s,curve),12),s))
                assert tuple(byname['tuned_simple_'+str(size)]['schedule'])==expected_simple
                for name in ['candidate_','tuned_simple_']:assert byname[name+str(size)]['offline_vector_queries']==63*size
            for name,key in [('sampling_oracle','exact'),('approximate_oracle','population')]:
                assert tuple(byname[name]['schedule'])==min(schedules(k),key=lambda s:(round(cost(s,curves[key]),12),s))
            assert tuple(byname['uniform']['schedule'])==tuple(6//k+int(i<6%k) for i in range(k))
            paired.append(byname['tuned_simple_256']['expected_approximate_kl']-byname['candidate_256']['expected_approximate_kl'])
        reductions.append(sum(paired)/3)
    summary=json.loads((args.directory/'summary.json').read_text());assert summary['complete'] and summary['cases']==32 and summary['policy_rows']==672
    assert np.max(np.abs(np.array(reductions)-summary['paired_case_reductions']))<1e-12
    assert abs(sum(reductions)/32-summary['primary_mean_kl_reduction_nats'])<1e-12
    # This is a conditional finite-family bootstrap, not a language-generalization interval.
    boot=np.mean(np.random.RandomState(90799).choice(reductions,size=(2000,32),replace=True),axis=1)
    assert np.max(np.abs(np.quantile(boot,[.025,.975])-summary['conditional_case_bootstrap_95']))<1e-12
    print(json.dumps({'independent_check':'passed','direct_partition_distributions':checked_partitions,'all_schedule_values':checked_schedules,'cases':32}))


if __name__=='__main__':main()
