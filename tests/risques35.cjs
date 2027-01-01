'use strict';
const assert=require('node:assert/strict');
const plan=require('../demande/risques35.js');
const projets=[{cout:40,valeur:35,jours:30,experts:12},{cout:35,valeur:65,jours:40,experts:5},{cout:55,valeur:140,jours:50,experts:22}];
// Énumérer les politiques entières, sans optimisation conditionnelle intermédiaire.
function brute(v){
 let best=-Infinity;
 for(let a=0;a<4;a++)for(let policy=0;policy<256;policy++){
  const A=a&1,B=a>>1;
  if(40*A+35*B>v.budget||30*A+40*B>v.jours1||12*A+5*B>v.expert1)continue;
  let sum=0;
  for(let i=0;i<4;i++){
   const grant=i&1,late=i>>1;
   const w=(grant?v.chance:100-v.chance)*(late?v.retard:100-v.retard);
   if(w===0)continue;
   const b=(policy>>(2*i))&1,c=(policy>>(2*i+1))&1;
   const extra=late*A*v.reprise;
   const cout=40*A+35*(B+b)+55*c+v.surcout*late*A;
   if(B+b>1||c>A*(1-late)||cout>v.budget+grant*v.renfort||
      40*b+50*c+extra>v.jours2||5*b+22*c+extra>v.expert2){sum=-Infinity;break;}
   sum+=w*(35*A+65*(B+b)+140*c-cout);
  }
  best=Math.max(sum,best);
 }
 return best;
}
const base={projets,budget:75,renfort:55,chance:60,retard:20,surcout:5,reprise:5,jours1:30,jours2:50,expert1:15,expert2:25};
assert.equal(plan(base).valeur,480000);
assert.equal(plan({...base,retard:0}).valeur,580000);
assert.equal(plan({...base,expert1:11}).valeur,300000);
assert.throws(()=>plan({...base,retard:101}),RangeError);
let n=0;
for(const chance of [0,20,60,100])for(const retard of [0,1,20,100])
for(const budget of [35,75,95,130])for(const surcout of [0,5,50])
for(const expert2 of [0,5,22,25])for(const jours1 of [30,70])for(const jours2 of [40,50,90]){
 const v={...base,chance,retard,budget,surcout,expert2,jours1,jours2};
 const p=plan(v);
 assert.equal(p.valeur,brute(v));
 assert.equal(p.branches.reduce((a,x)=>a+x.proba,0),10000);
 n++;
}
console.log(n);
