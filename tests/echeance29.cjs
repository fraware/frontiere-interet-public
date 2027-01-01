"use strict";
const assert=require("node:assert/strict");
const sequences=require("../demande/sequence27.js");
const portefeuilles=require("../demande/portefeuille26.js");
const valeur=require("../demande/information24.js");
const d=require("../demande/defaut25.json");
const r=valeur(d.base,[d.interne,d.mixte],{...d.plage,...d.information},require("../demande/hybride22.js"));
const devis=(p,q)=>Array.from({length:5},()=>({prix:1800,attente:250,p,q}));
const proche=(a,b)=>assert(Math.abs(a-b)<1e-5,a+" ≠ "+b);
const e=devis(.9,.9).map(x=>({...x,delai:5,limite:10}));
const plan=(lien,jour=50,offres=e)=>sequences(r,offres,4000,.5,{jour,lien}).classement;
const sim=x=>sequences(r,e,4000,.5,{jour:50,lien:0,...x});
assert.equal(sim({horizon:9}).classement.length,1);
assert(sim({horizon:10}).classement.some(x=>x.j>=0));
assert(sim({horizon:10}).classement.filter(x=>x.j===-2).every(x=>x.regles.every(b=>b.suivante===-1)));
assert.equal(sim({abandon:0}).depart,3);
assert.equal(sim({abandon:0}).classement[0].i,-1);
for(const j of [1,-1]){
 const gain=perte=>sim({perte}).classement.find(x=>x.i===0&&x.j===j).net;
 proche(gain(0)-gain(400),j<0?400:800);
}
for(const x of [{perte:-1},{abandon:NaN},{horizon:Infinity}])assert.throws(()=>sim(x),RangeError);
