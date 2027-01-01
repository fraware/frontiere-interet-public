'use strict';
const plan=require('../demande/apprentissage37.js'), assert=require('node:assert/strict');
// Autre méthode, énumération des politiques à deux périodes avant le tirage.
let n=0;
for(const risque of [0,20,50,100])for(const stock of [0,1,7,10])
for(const gain of [0,2])for(const usure of [0,1,4])for(const credit of [0,700,2100]) {
 const x={risque,stock,gain,usure,credit,h:2,besoin:6,prix:700,perte:1500};
 const {politique,temoin}=plan(x);
 let best=Infinity, initial,zero;
 for(let a=0;a<=credit/700 && a+stock<=10;a++){
   const j=stock+a;
   for(let b=0;b<=credit/700-a;b++)for(let c=0;c<=credit/700-a;c++){
     let somme=0,ok=true;
     for(const i of [0,1])for(const k of [0,1]){
       let t=i?(j?Math.min(10,j+gain):0):Math.max(0,j-usure);
       const ajout=i?b:c;
       if (t+ajout>10)ok=false;
       const cout=700*(a+ajout)+1500*(i*Math.max(0,6-j)+k*Math.max(0,6-t-ajout));
       somme+=cout*(i?risque:100-risque)*(k?risque:100-risque);
     }
     if(!a&&!b&&!c)zero=somme;
     if(ok&&somme<best){best=somme;initial=a;}
   }
 }
 assert.equal(politique.total,BigInt(best));assert.equal(politique.a,initial);
 assert.equal(temoin,BigInt(zero));n++;
}
assert.throws(()=>plan({}),RangeError);
console.log(n);
