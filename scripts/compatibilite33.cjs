"use strict";
const assert = require("node:assert/strict");
const {createRequire} = require("node:module");
const path = require("node:path");
const local = createRequire(path.join(process.cwd(),"package.json"));
const ajv = createRequire(local.resolve("ajv"));
const [eq,st]=["fast-deep-equal","fast-json-stable-stringify"];
for(const [i,name] of [eq,st].entries()){
  assert.equal(ajv.resolve(name),local.resolve(name));
  const alt=(Number(process.argv[2])&(1<<i))!==0;
  const meta=local(name+"/package.json");
  assert.equal(meta.name,alt?["frontiere-util-strict","fast-stable-stringify"][i]:name);
  assert.equal(meta.version,alt?"1.0.0":["3.1.3","2.1.0"][i]);
}
const equal=local(eq), stable=local(st);
const Ajv=local("ajv");
const valid=new Ajv().compile({type:"array",uniqueItems:true});
for(let i=0;i<100;i++){
  const a={z:i,a:[true,null,{x:i}]}, b={a:[true,null,{x:i}],z:i},c={...a,z:i+1};
  assert.equal(equal(a,b),true);
  assert.equal(equal(a,c),false);
  assert.equal(stable(a),JSON.stringify(b));
  assert.equal(valid([a,b]),false);
  assert.equal(valid([a,c]),true);
}
// Écart connu entre les deux implémentations sur les zéros signés.
assert.equal(equal(-0,0),!(Number(process.argv[2])&1));
