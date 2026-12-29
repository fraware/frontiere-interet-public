const assert=require('node:assert/strict');
const {orientation}=require('../demande/publics21.js');
const {scenario}=require('../demande/decision20.js');
for(const echec of [4.9,4.7,6.3,20,100]){
 const h={poste:73296,effectif:1,maintien:20000,transition:50000,ans:5,taux:3,prix:110000,delai:6,recrutement:5000,echec,parallele:3,perdu:50};
 const c=scenario(h);
 const notes=['Direction','Administration','Entreprise'].map(x=>orientation(x,h,c,String));
 assert.equal(new Set(notes).size,3);
 assert.ok(notes.every(x=>!(/NaN|undefined|null/.test(x))));
 assert.ok(notes[1].includes(echec===100?'Aucune économie':'mois 10'));
 console.log(echec,c.gain,c.seuil);
}
