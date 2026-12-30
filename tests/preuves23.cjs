const assert=require("node:assert/strict");
const calcul=require("../demande/hybride22.js"),sim=require("../demande/preuves23.js");
const base={prix:100000,ans:4,taux:0};
const a={equipe:40000,maintien:8000,depart:10000,delai:2,double:2,risque:10},b={...a,reste:24000};
for(const marge of [0,15,100])for(const retard of [0,3,48])for(const risque of [0,20,100]){
 const res=sim(base,[a,b],marge,retard,risque,calcul);
 assert.equal(res.n,432);
 for(const [i,x] of [a,b].entries()){
 const valeurs=[];
 for(const prix of [1-marge/100,1,1+marge/100])for(const f of [1-marge/100,1,1+marge/100])for(const d of [0,retard])for(const r of [0,risque]){
 const p=Math.min(1,(r+x.risque)/100),ex=base.prix*prix;
 const interne=f*(x.equipe+x.maintien+(x.reste||0));
 const cout=f*x.depart+p*4*ex+(1-p)*(ex*Math.min(48,x.delai+d+x.double)+interne*Math.max(0,48-x.delai-d))/12;
 valeurs.push(Math.round(cout));
 }
 assert.deepEqual(res.bornes[i+1],[Math.min(...valeurs),Math.max(...valeurs)]);
 }
}
assert.deepEqual(sim(base,[a,b],0,0,0,calcul).gagnants,["Interne"]);
assert(sim(base,[a,b],100,48,100,calcul).gagnants.length>1);
