const assert = require("node:assert/strict");
const valeur = require("../demande/information24.js");
const calcul = require("../demande/hybride22.js");
const base = { prix:100, taux:0, ans:1 };
const projet = { depart:100, equipe:0, maintien:0, reste:0, delai:0, double:0, risque:0 };
const marge = { centre:0, stress:0, retard:0, risque:0, ecart:50 };
// Coût externe ou transition de 50 ou 150, indépendants. Minima 50,50,50,150.
const a=valeur(base,[projet,projet],marge,calcul);
assert.equal(a.plafond,25);
assert.deepEqual(a.partiels,[25,0,25,0,0]);
let n=0;
for(const centre of [0,25,50,100])for(const stress of [0,25,50,100])
for(const ecart of [0,15,50,100])for(const taux of [0,3,10]){
  const r=valeur({...base,taux},[projet,{...projet,depart:30,equipe:40,reste:20}],{centre,stress,ecart,retard:3,risque:25},calcul);
  assert.ok(r.plafond>=0 && r.apres<=r.avant+1e-8);
  assert.ok(r.partiels.every(x=>x>=0 && x<=r.plafond+1e-8));
  if((!ecart || centre===100) && [0,100].includes(stress))assert.ok(r.plafond<1e-8);
  n++;
}
console.log(n,"configurations et exemple analytique vérifiés");
