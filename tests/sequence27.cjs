"use strict";
const assert=require("node:assert/strict");
const sequences=require("../demande/sequence27.js");
const portefeuilles=require("../demande/portefeuille26.js");
const valeur=require("../demande/information24.js");
const d=require("../demande/defaut25.json");
const r=valeur(d.base,[d.interne,d.mixte],{...d.plage,...d.information},require("../demande/hybride22.js"));
const devis=(p,q)=>Array.from({length:5},()=>({prix:1800,attente:250,p,q}));
const proche=(a,b)=>assert(Math.abs(a-b)<1e-5,a+" ≠ "+b);
// Calcul indépendant par énumération des deux indicateurs binaires de fiabilité.
function controle(e,i,j,t){
  const u=e[i],v=e[j],a=Math.min(u.q,v.q);
  const pa=(k,z,bon,x)=>z===null?1-e[k].p:e[k].p*(bon?Number(z===x):r.dimensions[k].find(b=>b[0]===z)[1]);
  const sig=k=>[null,...r.dimensions[k].map(x=>x[0])];
  let total=0;
  for(const z of sig(i))for(const w of sig(j)){
    const c=[0,0,0];
    for(const s of r.scenarios)for(const m of [0,1])for(const n of [0,1]){
      const ind=(m?u.q:1-u.q)*(n?v.q:1-v.q);
      const lie=m?(n?a:u.q-a):(n?v.q-a:1-Math.max(u.q,v.q));
      const p=s.poids*((1-t)*ind+t*lie)*pa(i,z,m,s.etats[i])*pa(j,w,n,s.etats[j]);
      for(let k=0;k<3;k++)c[k]+=p*s.montants[k];
    }
    total+=Math.min(...c);
  }
  return r.avant-total-u.prix-v.prix-Math.max(u.attente,v.attente);
}
const e=devis(.9,.9),ex=sequences(r,e,4000,.5);
assert.equal(ex.classement[0].net.toFixed(2),"1885.77");
proche(ex.classement[0].prix,3195);
assert.deepEqual(ex.classement[0].regles.map(x=>x.suivante),[1,3,-1,3]);
assert.equal(sequences(r,e,0,1).classement[0].mode,"aucune");
assert.throws(()=>sequences(r,e,100,-.2),RangeError);
for(const [p,q] of [[0,1],[1,0],[1,1],[.8,.4],[.3,.72]]){
  const f=devis(p,q);
  f[2]={prix:1100,attente:550,p:.84,q:.63};
  const reference=portefeuilles(r,f,4000);
  for(const t of [0,.5,1]){
    const s=sequences(r,f,4000,t);
    proche(s.classement.find(x=>x.i===0&&x.j===2).net,controle(f,0,2,t));
    for(const x of s.classement){
      if(x.i<0)continue;
      assert(x.prix<=4000+1e-6&&x.net<=r.plafond+1e-6);
      proche(x.net,(1-t)*x.bas+t*x.haut);
      proche(x.regles.reduce((a,b)=>a+b.probabilite,0),1);
      for(const b of x.regles)assert(f[x.i].prix+(f[b.suivante]?.prix||0)<=4000);
      if(x.j===-2)assert(x.net+1e-6>=s.classement.find(y=>y.i===x.i&&y.j===-1).net);
      else if(t===0)proche(x.net,reference.find(y=>y.mask===((1<<x.i)|(x.j<0?0:1<<x.j))).net);
    }
  }
}
console.log("15 scénarios, lois jointes, décisions adaptatives, plafond, budget et cas limites vérifiés");
