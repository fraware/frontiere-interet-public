"use strict";
const assert = require("node:assert/strict");
const plans = require("../demande/credits30.js");
const calcul = require("../demande/hybride22.js");
const base = {ans:3,taux:0,prix:200};
const x = {equipe:100,maintien:0,depart:0,delai:0,double:0,risque:0};
const modes = [x,{...x,equipe:500}];
const large = [900,900,900];
const prix = [200,200,40];
const p = plans(base,modes,large,prix,10)[0];
assert.deepEqual([p.mode,p.debut,p.fin],["Interne",0,2]);
assert.ok(Math.abs(p.actualise-250)<1e-8);
assert.equal(plans(base,modes,[0,900,900],prix,10).length,0);
assert.throws(()=>plans(base,modes,large,[200,-1,40],10),RangeError);
assert.equal(plans(base,[{...x,risque:1},modes[1]],[150,900,900],prix,10).length,0);
for(const taux of [0,3,7])for(const risque of [0,15,99])for(const delai of [0,7,17]){
  const b={...base,taux},y={...x,delai,risque,depart:33,double:4};
  const r=plans(b,[y,x],large,[200,200,200],10)
    .find(a=>a.mode==="Interne"&&a.debut===0&&a.fin===3);
  assert.ok(Math.abs(r.actualise-calcul(b,y).cout)<1e-8);
}
