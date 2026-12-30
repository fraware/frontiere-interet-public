"use strict";
const assert=require("node:assert/strict");
const classer=require("../demande/portefeuille26.js");
const valeur=require("../demande/information24.js");
const seul=require("../demande/etudes25.js");
const d=require("../demande/defaut25.json");
const r=valeur(d.base,[d.interne,d.mixte],{...d.plage,...d.information},require("../demande/hybride22.js"));
const proche=(x,y)=>assert(Math.abs(x-y)<1e-6, x+" vs "+y);
function devis(q,p){return Array.from({length:5},()=>({prix:1800,attente:250,q,p}));}
// Calcul direct du minimum pour chaque observation jointe, sans agrégation intermédiaire.
function direct(e,indices){
 let cout=0;
 function visiter(i,poids){
  if(i===indices.length){
    cout+=Math.min(...r.totaux.map((_,j)=>r.scenarios.reduce((t,s,k)=>t+s.montants[j]*poids[k],0)));
    return;
  }
  const k=indices[i],{q,p}=e[k];
  visiter(i+1,poids.map(v=>v*(1-p)));
  for(const [z,m] of r.dimensions[k]){
    visiter(i+1,poids.map((v,n)=>v*p*(q*Number(r.scenarios[n].etats[k]===z)+(1-q)*m)));
  }
 }
 visiter(0,r.scenarios.map(s=>s.poids));
 return r.avant-cout;
}
for(const [q,p] of [[1,1],[0,1],[1,0],[.9,.9],[.32,.68]]){
 const e=devis(q,p),t=classer(r,e,4000);
 assert.equal(new Set(t.map(x=>x.mask)).size,32);
 assert.equal(t.filter(x=>x.admis).length,16);
 const a=seul(r.groupes,r.dimensions,r.totaux,{fidelite:q*100,exploitation:p*100,etude:1800,attente:250});
 for(const x of t){
   if(q*p===0)proche(x.brut,0);
   if(x.indices.length===1)proche(x.net,a[x.indices[0]].net);
   if(q*p===1&&x.mask===31)proche(x.brut,r.plafond);
   assert.equal(x.attente,x.mask?250:0);
   for(const y of t)if((x.mask&y.mask)===x.mask)assert(y.brut>=x.brut-1e-6);
 }
 if(q===.9){
   const b=t.find(x=>x.admis);
   assert.equal(b.mask,9);assert.equal(b.net.toFixed(2),"996.54");
   assert.equal(t[0].mask,11);
 }
}
const e=devis(.75,.85);
e[3]={prix:500,attente:490,q:.48,p:.4};
const t=classer(r,e,0);
assert.equal(t.find(x=>x.admis).mask,0);
for(const x of t)proche(x.brut,direct(e,x.indices));
assert.throws(()=>classer(r,devis(1.1,.5),0),RangeError);
console.log("32 combinaisons vérifiées par énumération indépendante");
