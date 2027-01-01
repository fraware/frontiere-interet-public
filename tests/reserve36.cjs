'use strict';
// Oracle par énumération de chaque répartition, y compris les probabilités intérieures.
const assert=require('node:assert/strict');
const choisir=require('../demande/reserve36.js');
const def={pa:40,pb:30,commun:25,ja:8,jb:6,la:2000,lb:1500,libres:8,plafond:6,prix:300,budget:1800};
const ref=choisir(def);
assert.deepEqual([ref.base.gain,ref.base.j,ref.indep.j,ref.robuste.gain],[4500000,6,0,9000000]);
for(const mod of [{commun:31},{pa:90,commun:10},{ja:1.5},{budget:-1},{prix:NaN}])
  assert.throws(()=>choisir({...def,...mod}),RangeError);
function oracle(v){
  const candidats=[];
  for(let j=0;j<=v.plafond;j++){
    if(j*v.prix>v.budget)continue;
    const pertes=[0,1,2,3].map(mask=>{
      let p=Infinity;
      for(let x=0;x<=v.libres+j;x++) {
        const manqueA=Math.max(0,v.ja-x),manqueB=Math.max(0,v.jb-v.libres-j+x);
        p=Math.min(p,(mask&1?manqueA*v.la:0)+(mask&2?manqueB*v.lb:0));
      }
      return p+j*v.prix;
    });
    const cout=q=>pertes.reduce((s,p,i)=>s+p*[10000-100*(v.pa+v.pb)+q,100*v.pa-q,100*v.pb-q,q][i],0);
    let pire=0;
    for(let k=Math.max(0,v.pa+v.pb-100);k<=Math.min(v.pa,v.pb);k++)pire=Math.max(pire,cout(100*k));
    candidats.push({j,pire,cout});
  }
  const r=choisir(v);
  for(const x of [r.base,r.indep,r.bas,r.haut]){
    const [best]=candidats.slice().sort((a,b)=>a.cout(x.q)-b.cout(x.q));
    assert.deepEqual([x.j,x.cout,x.gain],[best.j,best.cout(x.q),candidats[0].cout(x.q)-best.cout(x.q)]);
  }
  candidats.sort((a,b)=>a.pire-b.pire);
  assert.deepEqual([r.robuste.j,r.robuste.pire],[candidats[0].j,candidats[0].pire]);
}
let n=0;
for(const pa of [0,20,50,73,100])for(const pb of [0,25,60,100])
for(const la of [0,2,5])for(const lb of [1,2,6])for(const libres of [0,3,6,9])
for(const prix of [0,1,3])for(const budget of [0,4,50]) {
  oracle({pa,pb,commun:Math.min(pa,pb),la,lb,libres,prix,budget,ja:3,jb:5,plafond:9});
  n++;
}
console.log(n);
