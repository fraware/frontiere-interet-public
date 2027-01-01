"use strict";
const assert=require("node:assert/strict");
const choix=require("../demande/decisions33.js");
const ancien=require("../demande/decisions32.js");
const base={prior:45,precision:80,etude:3000,capital:60000,gain:50000,perte:45000,
         caisse:50000,apport:10000,plafond:70000,retard:1000,copie:50,financement:80};
assert.equal(choix(base).net,4152);
assert.equal(choix(base).plan[0].action,"Attendre");
assert.throws(()=>choix({...base,copie:101}));
// Référence indépendante : énumérer les mondes, puis partitionner uniquement
// sur les observations connues de la personne qui décide.
function oracle(x){
  const mondes=[];
  const tirage=p=>[[true,p/100],[false,1-p/100]];
  for(const [ok,a] of tirage(x.prior))
  for(const [juste,b] of tirage(x.precision))
  for(const [autre,c] of tirage(x.precision))
  for(const [copie,d] of tirage(x.copie))
  for(const [f,e] of tirage(x.financement))
  for(const [g,h] of tirage(x.financement)){
    if(a*b*c*d*e*h)mondes.push({ok,p:a*b*c*d*e*h,signaux:[juste===ok,(copie?juste:autre)===ok],fonds:[f,g]});
  }
  function optimiser(t,n,nb,solde){
    let best=0;
    const libre=Math.min(x.plafond-nb*x.etude,solde);
    if(libre>=x.capital)best=Math.max(0,t.reduce((v,r)=>v+r.p*(r.ok?x.gain:-x.perte),0));
    if(n===2)return best;
    for(const etude of [0,1]){
      const cout=x.etude*etude;
      if(cout>libre)continue;
      let valeur=0;
      for(const r of t)valeur-=r.p*(x.retard+cout);
      for(const recu of [true,false])for(const signe of etude?[true,false]:[null]){
        const s=t.filter(r=>r.fonds[n]===recu && (!etude||r.signaux[nb]===signe));
        if(s.length)valeur+=optimiser(s,n+1,nb+etude,solde-cout+(recu?x.apport:0));
      }
      best=Math.max(best,valeur);
    }
    return best;
  }
  return optimiser(mondes,0,0,x.caisse);
}
let n=0;
for(const prior of [0,30,45,65,100])for(const precision of [50,70,100])
for(const caisse of [0,50000,80000])for(const financement of [0,65,100])
for(const copie of [0,40,100])for(const etude of [0,2000,30000]){
 const o={...base,prior,precision,caisse,financement,copie,etude};
 const r=choix(o);
 assert.ok(Math.abs(r.net-oracle(o))<1e-6);
 if(!copie && financement===100)assert.equal(r.net,ancien(o).net);
 assert.ok(r.plan.every(x=>x.disponible>=0));
 n++;
}
console.log(n);
