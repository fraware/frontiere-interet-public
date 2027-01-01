'use strict';
// Sous-ensemble commun testé sur les distributions épinglées. Linux uniquement.
const path = require('node:path');
const util = require('node:util');
function parse(s) {
  const pos=s.lastIndexOf('/');
  const parts=path.posix.parse(s.slice(pos+1));
  return {...parts,root:s.startsWith('/')?'/':'',dir:pos<0?'':s.slice(0,pos)};
}
parse.posix=parse;
parse.win32=path.win32.parse;
const units={ms:1,s:1000,m:60000,h:3600000,d:86400000,w:604800000,y:31557600000};
function ms(x,options={}) {
  if(typeof x==='string' && x.length) {
    if(x.length>100)return;
    const m=/^(-?(?:\d+)?\.?\d+) *(ms|s|m|h|d|w|y|msecs?|milliseconds?|secs?|seconds?|mins?|minutes?|hrs?|hours?|days?|weeks?|yrs?|years?)?$/i.exec(x);
    if(!m)return;
    const u=(m[2]||'ms').toLowerCase();
    return Number(m[1])*units[/^(ms|mill)/.test(u)?'ms':u[0]];
  }
  if(!Number.isFinite(x))throw new Error('durée invalide');
  for(const [k,label] of [['d','day'],['h','hour'],['m','minute'],['s','second']]) {
    const n=x/units[k];
    if(Math.abs(n)>=1)return Math.round(n)+(options.long?' '+label+(Math.abs(n)>=1.5?'s':''):k);
  }
  return x+(options.long?' ms':'ms');
}
function equal(a,b){
  if(a===b)return true;
  if(!a || !b || typeof a!=='object' || typeof b!=='object')return Number.isNaN(a)&&Number.isNaN(b);
  if(a.constructor!==b.constructor)return false;
  if(Array.isArray(a))return a.length===b.length && a.every((v,i)=>equal(v,b[i]));
  if(a.constructor!==Object)return util.isDeepStrictEqual(a,b);
  const keys=Object.keys(a);
  return keys.length===Object.keys(b).length && keys.every(k=>Object.hasOwn(b,k)&&equal(a[k],b[k]));
}
function stable(value,options={}){
  const stack=new Set(), cmp=typeof options==='function'?options:options.cmp;
  function encode(v){
    if(v && typeof v.toJSON==='function')v=v.toJSON();
    if(v===null || typeof v!=='object')return JSON.stringify(v);
    if(stack.has(v)){
      if(options.cycles)return '"__cycle__"';
      throw new TypeError('cycle');
    }
    stack.add(v);
    let s;
    if(Array.isArray(v))s='['+Array.from(v,x=>encode(x)??'null').join(',')+']';
    else {
      const keys=Object.keys(v).sort(cmp?(a,b)=>cmp({key:a,value:v[a]},{key:b,value:v[b]}):undefined);
      const pairs=[];
      for(const k of keys){
        const z=encode(v[k]);
        if(z!==undefined)pairs.push(JSON.stringify(k)+':'+z);
      }
      s='{'+pairs.join(',')+'}';
    }
    stack.delete(v);
    return s;
  }
  return encode(value);
}
module.exports={'path-parse':parse,ms,'fast-deep-equal':equal,'fast-json-stable-stringify':stable};
