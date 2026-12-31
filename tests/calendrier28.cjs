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
const normal=plan(0),partage=plan(1);
for(const [a,b] of [[normal,5.95],[partage,5.5]]){
 const p=a.find(x=>x.i===0&&x.j===1);
 proche(p.jours,b);
 proche(a.find(x=>x.i===0&&x.j===-1).jours,5.5);
}
const ancien=sequences(r,e,4000,.5).classement;
for(const a of plan(0,50,e.map(x=>({...x,limite:5})))){
 proche(a.net,ancien.find(b=>b.i===a.i&&b.j===a.j).net);
}
for(const p of [0,1])assert(plan(1,50,e.map(x=>({...x,p}))).every(x=>Number.isFinite(x.net)));
assert.throws(()=>plan(.2,50,e.map(x=>({...x,limite:4}))),RangeError);
assert.equal(plan(.9,10000000)[0].i,-1);
for(const a of [normal,partage])console.log(a[0].net,a[0].jours,a[0].regles.map(x=>x.suivante));
