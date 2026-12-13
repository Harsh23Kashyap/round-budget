import fs from 'node:fs';
import {evaluate} from './website/domain.mjs';
let count=0;
for(let i=1;i<=32;i++){
  const id='C'+String(i).padStart(2,'0'),data=JSON.parse(fs.readFileSync(new URL('./website/data/'+id+'.json',import.meta.url)));
  for(const r of data.result.all_schedule_costs){const got=evaluate(data,r.schedule);if(Math.abs(got.expected_approximate_kl-r.expected_approximate_kl)>1e-12||Math.abs(got.sampling_kl-r.expected_exact_kl)>1e-12)throw Error('Browser calculation differs from exact checked result');count++;}
  for(const bad of [[],[6],[0,3,3],[1,1,1],[1.5,1.5,3],[1,1,1,1,2],[-1,3,4]]){let rejected=false;try{evaluate(data,bad);}catch{rejected=true;}if(!rejected)throw Error('Invalid schedule accepted');}
}
console.log(count+' browser schedule calculations match independently enumerated science; invalid inputs rejected.');
