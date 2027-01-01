'use strict';
// Sous-ensemble Client de Knex. Banc local jetable sans données personnelles.
const {EventEmitter}=require('node:events');
const fs=require('node:fs');
const journal=require('node:path').resolve(__dirname,'../../pilotage37.log');
const postgres=require('postgres');
// Transport PostgreSQL local distinct de la simulation HTTP des tests.
const { Socket } = require('node:net');
function socket() {
  return new Promise((resolve,reject)=>{
    const s=new Socket();
    s.once('error',reject);
    s.connect(54551,'127.0.0.1',()=>resolve(s));
  });
}

class Client extends EventEmitter {
  constructor(config){
    super();
    const u=new URL(config.connectionString);
    if(u.hostname!=='127.0.0.1'||u.port!=='54551')throw Error('Base locale requise');
    // Un seul canal par client pour préserver les transactions explicites Knex.
    this.sql=postgres(u.href,{max:1,socket,prepare:false,onnotice:()=>{}});
  }
  async connect(){await this.sql.unsafe('select 1');}
  query(q,cb){
    const {text,values=[]}=typeof q==='string'?{text:q}:q;
    if(typeof cb!=='function'||typeof text!=='string'||q.rowMode)throw Error('API hors périmètre');
    this.sql.unsafe(text,values).then(r=>{
      const result=x=>({command:x.command,rows:Array.from(x),rowCount:x.count});
      const multi=Array.isArray(r[0])&&r[0].command;
      fs.appendFileSync(journal,(multi?'MULTI':r.command)+'\n');
      cb(null,multi?r.map(result):result(r));
    },cb);
  }
  end(cb){this.sql.end().then(()=>cb(),cb);}
}
module.exports={Client};
