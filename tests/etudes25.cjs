"use strict";
const assert = require("node:assert/strict");
const evaluer = require("../demande/etudes25.js");
const valeur = require("../demande/information24.js");
const calcul = require("../demande/hybride22.js");
const proche = (a,b) => assert.ok(Math.abs(a-b)<1e-6, a+" ≠ "+b);
let compte=0;
for(const centre of [0,25,50,100]) for(const stress of [0,25,100]) for(const ecart of [0,15,50,100]){
  const projet={depart:100,equipe:32,maintien:50,reste:0,delai:2,double:2,risque:10};
  const r=valeur({prix:110,taux:3,ans:4},[projet,{...projet,equipe:12,reste:40,delai:0}],
    {centre,stress,ecart,retard:3,risque:40},calcul);
  const precedent=r.groupes.map(()=>0);
  for (const fidelite of [0,25,50,75,100]) for (const exploitation of [0,90,100]){
    const a=evaluer(r.groupes,r.dimensions,r.totaux,{fidelite,exploitation,etude:5,attente:2});
    a.forEach((x,i)=>{
      // Calcul indépendant par énumération des couples état vrai et signal reçu.
      let cout=0;
      for(const [signal,p] of r.dimensions[i]){
        if(!p)continue;
        const c=[0,0,0];
        for(const [etat,v] of r.groupes[i]){
          const conditionnelle=(etat===signal?fidelite/100:0)+(1-fidelite/100)*p;
          v.forEach((z,j)=>{c[j]+=z*conditionnelle;});
        }
        cout+=Math.min(...c);
      }
      proche(x.gain, (r.avant-cout)*exploitation/100);
      proche(x.net,x.gain-7);
      assert.ok(x.gain>=0 && x.gain<=r.partiels[i]+1e-7);
      if(!fidelite||!exploitation)proche(x.gain,0);
      if(exploitation===100){
        assert.ok(x.gain>=precedent[i]-1e-7);
        precedent[i]=x.gain;
        if(fidelite===100)proche(x.gain,r.partiels[i]);
      }
    });
    compte++;
  }
}
const exemple = evaluer([new Map([[0,[0,50]],[1,[50,0]]])],[[[0,.5],[1,.5]]],[50,50],
  {fidelite:50,exploitation:80,etude:12,attente:3});
proche(exemple[0].gain,20);
proche(exemple[0].net,5);
assert.throws(()=>evaluer([],[],[],{fidelite:101,exploitation:100,etude:0,attente:0}),RangeError);
console.log(compte,"configurations, cinq facteurs, exemple analytique et rejet des valeurs invalides");
