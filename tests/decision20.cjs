const assert=require('node:assert/strict');
const {scenario,variations}=require('../demande/decision20.js');
const base={poste:73296,effectif:1,maintien:20000,transition:50000,ans:5,taux:3,prix:110000,delai:6,recrutement:5000,echec:20,parallele:3,perdu:50};
console.log(scenario(base));
for(const a of variations(base))for(const echec of [0,20,99,100])for(const parallele of [0,3,14,60]){
 const x={...a,echec,parallele},s=scenario(x);
 let g=-x.transition-x.recrutement;
 for(let m=x.delai;m<12*x.ans;m++){
  const net=(m>=x.delai+parallele?x.prix:0)-x.poste*x.effectif-x.maintien;
  g+=net/12/(1+x.taux/100)**(1+Math.floor(m/12));
 }
 assert.ok(Math.abs(g-s.succes)<1e-6);
 assert.ok(Math.abs(s.gain-((100-echec)*g-echec*(x.recrutement+x.transition*x.perdu/100))/100)<1e-6);
 if(s.seuil!==null)assert.ok(Math.abs(scenario({...x,prix:s.seuil}).gain)<1e-6);
 else assert.ok(echec===100||x.delai+parallele>=x.ans*12);
}
assert.throws(()=>scenario({...base,echec:101}));
assert.equal(scenario({...base,echec:100}).gain,-30000);
assert.equal(scenario({...base,echec:0,parallele:0}).gain,require('../demande/decision19.js').scenario(base).gain);
