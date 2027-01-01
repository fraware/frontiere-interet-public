/* Tester le sous-ensemble déclaré de chaque interface, sans remplacer le paquet publié. */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const equal = require('node:util').isDeepStrictEqual;
function comparer(alternatives = {}) {
const results = [];
function compare(nom, contrat, adapter, cases, use = (f, x) => f(x)) {
  adapter = alternatives[nom] || adapter;
  const ref = require(path.join(process.argv[2], nom, 'package'));
  const ecarts = [];
  cases.forEach((x,i) => {if (!equal(use(ref, x), use(adapter, x))) ecarts.push(i+1);});
  results.push({nom, contrat, essais: cases.length, divergences:ecarts.length, cas:ecarts.join(",")});
}
const strings = ['abc', '', '---', 'a+b-c', '?.', 'a/b', '\\', 'λ', '[x]', '^$', 'a b'];
compare('escape-string-regexp', 'expression littérale Unicode', s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&').replace(/-/g,'\\x2d'),strings,
  (f,x)=>strings.map(y=>new RegExp('^(?:'+f(x)+')$','u').test(y)));
compare('has-flag','option longue avant séparateur', (_flag,args)=>args.slice(0,args.includes('--')?args.indexOf('--'):args.length).includes('--verbose'),
 [[],['--verbose'],['--','--verbose'],['x','--verbose','--'],['--verbose=true']],(f,x)=>f('verbose',x));
compare('path-exists','existence synchrone', {sync:fs.existsSync},[__filename,__dirname,'','/','/dev/null',__filename+'/absent'],(f,x)=>f.sync(x));
compare('path-parse','chemin POSIX', path.posix.parse, ['/', '/a','..','.x','a/b.txt','test.tar.gz','a/','/a/b/']);
compare('path-key','clé PATH POSIX', ()=>'PATH',[{}, {Path:'X'}, {PATH:'Y'}],(f,x)=>f({env:x,platform:'linux'}));
compare('ms','conversion en millisecondes', s=>{
 const m=/^(-?\d+(?:\.\d+)?) *(ms|s|m|h|d)$/.exec(s);
 return m?Number(m[1])*({ms:1,s:1000,m:60000,h:3600000,d:86400000})[m[2]]:undefined;
},['0ms','2s','2 s','1.5h','-4m','1d','bad','1w']);
compare('fast-deep-equal','égalité de valeurs',equal,[[{},{}],[1,1],[1,'1'],[null,{}],[[1],[1]],[0,-0],[NaN,NaN]],(f,x)=>f(...x));
compare('fast-json-stable-stringify','objets JSON',x=>JSON.stringify(x,(_,v)=>v && typeof v==='object'&&!Array.isArray(v)?Object.fromEntries(Object.keys(v).sort().map(k=>[k,v[k]])):v),
 [null,1,[1,2],{b:2,a:1},{c:{y:true,a:null}},{10:1,2:2}]);
compare('shebang-regex','première ligne interpréteur',/^#![^\r\n]*/,['#!/bin/sh','#!/bin/sh\na','x',' #!bash','#!','#!/bin/sh\r\n'],(f,x)=>x.match(f)?.[0]??null);
compare('xtend','fusion superficielle',(...args)=>Object.assign({},...args),[[{},{}],[{a:1},{a:2}],[null,{a:1}],[{a:1},{}],[{b:0},{a:false}]],(f,x)=>f(...x));
return results;
}
module.exports = comparer;
if(require.main===module) console.log(JSON.stringify(comparer()));
