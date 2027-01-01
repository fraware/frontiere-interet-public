"use strict";
const assert = require("node:assert/strict");
const {createRequire} = require("node:module");
const path = require("node:path");
const local = createRequire(path.join(process.cwd(),"package.json"));
const ajv = createRequire(local.resolve("ajv"));
const [eq,st]=["fast-deep-equal","fast-json-stable-stringify"];
for(const [i,name] of [eq,st].entries()){
  assert.equal(ajv.resolve(name),local.resolve(name));
  assert.equal(local(name+"/package.json").version,process.argv[2+i]);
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
