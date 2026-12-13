"""Generate prospective full-support inputs and calibration samples, without scoring."""
import json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parent
bits=((np.arange(64)[:,None]>>np.arange(6))&1).astype(int)
spins=2*bits-1
cases=[]
for index in range(32):
    seed=90700+index;rng=np.random.RandomState(seed);family=['product','mixture','chain','parity'][index//8]
    if family=='product':
        parameters={'probabilities':rng.uniform(.15,.85,6).tolist()}
        p=np.array(parameters['probabilities']);mass=np.prod(np.where(bits,p,1-p),axis=1)
    elif family=='mixture':
        parameters={'weight':float(rng.uniform(.25,.75)),'components':rng.uniform(.1,.9,(2,6)).tolist()}
        components=np.array(parameters['components']);w=parameters['weight']
        mass=w*np.prod(np.where(bits,components[0],1-components[0]),axis=1)+(1-w)*np.prod(np.where(bits,components[1],1-components[1]),axis=1)
    else:
        fields=rng.uniform(-.5,.5,6) if family=='chain' else rng.uniform(-.25,.25,6)
        coupling=rng.uniform(.3,1.4,5) if family=='chain' else float(rng.uniform(.4,1.4))
        parameters={'fields':fields.tolist(),'coupling':coupling.tolist() if family=='chain' else coupling}
        energy=spins@fields+(np.sum(spins[:,:-1]*spins[:,1:]*coupling,axis=1) if family=='chain' else coupling*np.prod(spins,axis=1))
        mass=np.exp(energy-np.max(energy));mass/=sum(mass)
    mass/=sum(mass);assert np.all(mass>0)
    profile=['early','late','middle','flat'][index%4];amplitude=float(rng.uniform(.2,.8));a=np.arange(6)/5
    errors=amplitude*({'early':1-a,'late':a,'middle':np.sin(np.pi*a)**2,'flat':np.ones(6)/2}[profile])
    samples=np.random.RandomState(seed+100000).choice(64,size=256,p=mass)
    cases.append({'id':f'C{index+1:02d}','seed':seed,'family':family,'parameters':parameters,'probabilities':mass.tolist(),'oracle_profile':profile,'amplitude':amplitude,'oracle_uniform_mix':errors.tolist(),'calibration_samples':samples.tolist()})
output=ROOT/'cohort.json'
if output.exists():raise FileExistsError('Refusing to replace a prospective cohort.')
output.write_text(json.dumps({'n':6,'cases':cases,'primary_calibration_size':256,'sensitivity_size':32,'round_budgets':[2,3,4],'log_units':'nats'},indent=2)+'\n')
print('Generated32 full-support inputs and independent calibration draws; no schedule scored.')
