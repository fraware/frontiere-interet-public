"use strict";
const assert=require("node:assert/strict");
const choix=require("../demande/decisions32.js");
const x={prior:45,precision:80,etude:3000,capital:60000,gain:50000,perte:45000,
         caisse:50000,apport:10000,plafond:70000,retard:1000};
assert.equal(choix(x).net,8580);
assert.deepEqual(choix(x).plan.map(t=>t.action),["Étudier","Attendre","Engager","Renoncer"]);
assert.equal(choix({...x,plafond:59999}).net,0);
assert.equal(choix({...x,prior:100,etude:999999}).net,49000);
assert.throws(()=>choix({...x,prior:101}));
// Contrôle distinct par énumération de toutes les politiques, y compris
// celles dont une branche est inaccessible. Valeurs conditionnelles par état.
function politiques(o,n=0,frais=0){
  const libre=Math.min(o.plafond,o.caisse+n*o.apport)-frais;
  const plans=[[0,0]];
  if(libre>=o.capital) plans.push([o.gain,-o.perte]);
  if(n<2) {
    for(const v of politiques(o,n+1,frais)) plans.push(v.map(x=>x-o.retard));
    if(libre>=o.etude) {
      const suite=politiques(o,n+1,frais+o.etude);
      for(const a of suite)for(const b of suite)plans.push([0,1].map(i=>{
        const p=i?1-o.precision/100:o.precision/100;
        return p*a[i]+(1-p)*b[i]-o.etude-o.retard;
      }));
    }
  }
  return plans;
}
for(const prior of [0,20,45,65,100])for(const precision of [50,70,100])
for(const caisse of [0,50000,80000])for(const plafond of [50000,60000,66000])
for(const etude of [0,2000,30000]){
  const o={...x,prior,precision,caisse,plafond,etude};
  const v=Math.max(...politiques(o).map(([a,b])=>(a*prior+b*(100-prior))/100));
  assert.ok(Math.abs(choix(o).net-v)<1e-7);
}
