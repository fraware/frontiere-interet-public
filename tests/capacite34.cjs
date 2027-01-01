const plan = require('../demande/capacite34.js');
const assert = require('node:assert/strict');
// Enumerate whole policies as triples of action sets, without backward induction.
const projets=[{cout:40,valeur:35,jours:3},{cout:35,valeur:65,jours:4},{cout:55,valeur:140,jours:5}];
function brut(v) {
 let best=0;
 for(let k=0;k<512;k++){
  const [a,b,c]=[k&7,(k>>3)&7,k>>6];
  if(a&4 || a&(b|c) || ((b|c)&4 && !(a&1)))continue;
  const sum=(m,f)=>projets.reduce((s,p,i)=>s+((m>>i)&1)*p[f],0);
  if(sum(a,'jours')>v.jours1 || Math.max(sum(b,'jours'),sum(c,'jours'))>v.jours2 ||
    sum(a|b,'cout')>v.budget || sum(a|c,'cout')>v.budget+v.renfort)continue;
  const gain=m=>sum(m,'valeur')-sum(m,'cout');
  best=Math.max(best,(100-v.chance)*gain(a|b)+v.chance*gain(a|c));
 }
 return best;
}
let n=0;
for(const budget of [0,35,40,75,95,130]) for(const renfort of [0,20,55])
for(const chance of [0,20,50,80,100]) for(const jours1 of [0,3,4,7]) for(const jours2 of [0,4,5,9]){
 const v={projets,budget,renfort,chance,jours1,jours2};
 assert.equal(plan(v).centimes,brut(v)); n++;
}
assert.throws(()=>plan({projets,budget:-1}),RangeError);
console.log(n);
