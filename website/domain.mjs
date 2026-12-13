export function evaluate(data,schedule){
  if(![2,3,4].includes(schedule.length)||schedule.some(n=>!Number.isInteger(n)||n<1)||schedule.reduce((s,n)=>s+n,0)!==6)throw Error('Use two, three or four positive integer blocks that sum to six.');
  let visible=0,total=0,exact=0;
  for(const size of schedule){total+=size*data.result.curves.population[visible];exact+=size*data.result.curves.exact[visible];visible+=size;}
  const sampling=Math.max(0,exact-data.result.entropy),kl=Math.max(0,total-data.result.entropy);
  return {schedule:[...schedule],rounds:schedule.length,sampling_kl:sampling,conditional_error:Math.max(0,kl-sampling),expected_approximate_kl:kl,knowledge:'saved population curves; evaluator calculation'};
}
