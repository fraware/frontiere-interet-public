'use strict';
const assert=require('node:assert/strict');
const path=require('node:path');
const copies=JSON.parse(process.argv[2]);
const load=k=>require(path.resolve(copies[k][0]));
for(const k of Object.keys(require('./adaptateurs35.cjs'))){
  assert.ok(copies[k].length);
  for(const dir of copies[k]){
    const loader=require('node:module').createRequire(path.resolve(dir,'..','..','package.json'));
    assert.equal(loader(k),require(path.resolve(dir,'adaptateurs35.cjs'))[k]);
  }
}
for(const s of ['/','/a','a/','/a/b/'])assert.equal(load('path-parse')(s).dir,s.slice(0,s.lastIndexOf('/')));
assert.equal(load('ms')('1w'),604800000);
assert.equal(load('fast-deep-equal')({a:[-0]},{a:[0]}),true);
assert.equal(load('fast-json-stable-stringify')({2:2,10:1}),'{"10":1,"2":2}');
