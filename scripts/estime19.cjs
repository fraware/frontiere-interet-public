// Exécuter depuis la racine du composant Estime avec ses dépendances installées.
const assert=require('node:assert/strict');
const path=require('node:path');
const esbuild=require(path.resolve('node_modules/esbuild'));
const fs=require('node:fs');
const out=fs.mkdtempSync(path.resolve('.controle-'));
try{
  const racine='src/app/core/services/utile/';
  const noms=['number-util.service','code-departement-utile.service'];
  esbuild.buildSync({entryPoints:noms.map(n=>racine+n+'.ts'),outdir:out,bundle:true,platform:'node',format:'cjs',outExtension:{'.js':'.cjs'}});
  const nombre=new (require(path.join(out,noms[0]+'.cjs')).NumberUtileService)();
  const zone=new (require(path.join(out,noms[1]+'.cjs')).CodeDepartementUtileService)(nombre);
  for(const [cp,dep] of [['75005','75'],['01000','01'],['95000','95'],['97100','971'],['97400','974']])assert.equal(zone.getCodeDepartement(cp),dep);
  assert.equal(nombre.replaceDotByComma(18.5),'18,5');
  assert.equal(nombre.getMontantSafe(undefined),0);
  assert.equal(nombre.getMontantSafe('123.5'),123.5);
  assert.equal(nombre.isNumeric('abc'),false);
  assert.equal(nombre.replaceCommaByDot(12.25),12.25);
  console.log('10 contrôles ciblés réussis');
} finally {fs.rmSync(out,{recursive:true,force:true})}
