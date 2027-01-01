// Reprendre les cas figés de 34, en substituant seulement les quatre candidats en défaut.
'use strict';
const assert = require('node:assert/strict');
const path = require('node:path');
const alternatives = require('./adaptateurs35.cjs');
const rows=require('./familles34.cjs')(alternatives);
assert.equal(rows.reduce((a,x)=>a+x.essais,0),65);
for(const row of rows)assert.equal(row.divergences,0,row.nom);
for(const [k,entrees] of Object.entries({
 'path-parse':['','..','./','a//','/b/c/','a.b.c','/résumé/é.txt','/x//b'],
 ms:['3 weeks','1.25 years','-2 days','0','15 minutes','10sec','.5h','-1.2w',123,3600000],
 'fast-deep-equal':[[[-0],[0]],[{a:NaN},{a:NaN}],[{a:0},{a:null}],[[0],[-0]],[{},[]]],
 'fast-json-stable-stringify':[{a:[undefined,NaN]},{a:{20:0,100:'a'}},{b:1,a:2},{b:Infinity},[null,false,-0]]
})){
 const original=require(path.join(process.argv[2],k,'package'));
 for(const x of entrees){
   const args=k==='fast-deep-equal'?x:[x];
   assert.deepEqual(alternatives[k](...args),original(...args),k);
 }
 rows.find(x=>x.nom===k).supplement=entrees.length;
}
console.log(JSON.stringify(rows));
