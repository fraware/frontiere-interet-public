'use strict';
const assert=require('node:assert/strict');
const load=require('node:module').createRequire(process.cwd()+'/package.json');
for(const k of Object.keys(require('./adaptateurs35.cjs'))){
  const f=load(k);
  assert.equal(f,require(require('node:path').dirname(load.resolve(k))+'/adaptateurs35.cjs')[k]);
}
for(const s of ['/','/a','a/','/a/b/'])assert.equal(load('path-parse')(s).dir,s.slice(0,s.lastIndexOf('/')));
assert.equal(load('ms')('1w'),604800000);
assert.equal(load('fast-deep-equal')({a:[-0]},{a:[0]}),true);
assert.equal(load('fast-json-stable-stringify')({2:2,10:1}),'{"10":1,"2":2}');
