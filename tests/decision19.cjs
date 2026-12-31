const {scenario,variations}=require('../demande/decision19.js');
const assert=require('node:assert/strict');
const p={poste:73296,effectif:1,maintien:20000,transition:50000,ans:5,taux:3,prix:110000,delai:6,recrutement:5000};
const t=variations(p);
assert.equal(t.length,27);
assert.equal(t.filter(x=>x.gain>0).length,18);
assert.equal(scenario(p).seuil.toFixed(2),'106729.41');
assert.equal(scenario({...p,delai:60}).seuil,null);
assert.equal(scenario({...p,delai:0,recrutement:0}).gain.toFixed(2),'26499.43');
for(const taux of [0,3,7])for(const x of t){
 let gain=-x.transition-x.recrutement;
 for(let mois=x.delai+1;mois<=x.ans*12;mois++)
   gain+=(x.prix-x.poste*x.effectif-x.maintien)/12/(1+taux/100)**Math.ceil(mois/12);
 assert.ok(Math.abs(gain-scenario({...x,taux}).gain)<1e-6);
}
console.log('81 recalculs mensuels et 5 contrôles de référence réussis');
