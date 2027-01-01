'use strict';
// Décision initiale unique. Les deux aléas indépendants sont ensuite observés.
function arbitrer35(v){
  const entier=(n,max=1e8)=>Number.isSafeInteger(n)&&n>=0&&n<=max;
  if(!['budget','renfort','jours1','jours2','expert1','expert2','surcout','reprise'].every(k=>entier(v[k])) ||
     !entier(v.chance,100)||!entier(v.retard,100)||v.projets.length!==3 ||
     !v.projets.every(x=>['cout','valeur','jours','experts'].every(k=>entier(x[k]))&&x.experts<=x.jours))
    throw new RangeError('Vérifiez les montants et les journées spécialisées incluses dans chaque projet.');
  const lots=Array.from({length:8},(_,m)=>{
    const t=v.projets.filter((_,i)=>m&(1<<i));
    const sum=k=>t.reduce((s,p)=>s+p[k],0);
    return {m,nom:['A','B','C'].filter((_,i)=>m&(1<<i)).join(' + ')||'Aucun',
      cout:sum('cout'),jours:sum('jours'),experts:sum('experts'),net:sum('valeur')-sum('cout')};
  });
  const tient=(p,b,j,e)=>p.cout<=b&&p.jours<=j&&p.experts<=e;
  let best=null;
  for(const a of lots.slice(0,4)){
    if(!tient(a,v.budget,v.jours1,v.expert1))continue;
    const branches=[];
    let valeur=0, possible=true;
    for(const finance of [false,true])for(const retard of [false,true]){
      const proba=(finance?v.chance:100-v.chance)*(retard?v.retard:100-v.retard);
      if(!proba)continue;
      const decalage=Boolean(retard&&(a.m&1));
      const j=decalage?v.reprise:0, s=decalage?v.surcout:0;
      const b=v.budget-a.cout+(finance?v.renfort:0)-s;
      // A est un investissement de première période. C exige A livré à temps.
      const options=lots.filter(p=>!(p.m&1)&&!(p.m&a.m)&&
        (!(p.m&4)||((a.m&1)&&!decalage))&&tient(p,b,v.jours2-j,v.expert2-j));
      if(!options.length){possible=false;break;}
      const p=options.sort((x,y)=>y.net-x.net||x.cout-y.cout||x.jours-y.jours)[0];
      const net=a.net+p.net-s;
      valeur+=net*proba;
      const deja=branches.find(x=>x.finance===finance&&x.decalage===decalage);
      if(deja)deja.proba+=proba;
      else branches.push({finance,decalage,proba,nom:p.nom,net});
    }
    if(possible&&(!best||valeur>best.valeur||(valeur===best.valeur&&a.cout<best.a.cout)))
      best={a,branches,valeur};
  }
  return best;
}
if(typeof module!=='undefined')module.exports=arbitrer35;
else {
  const form=document.querySelector('#capacite34'), sortie=form.querySelector('output');
  const euro=n=>n.toLocaleString('fr-FR',{style:'currency',currency:'EUR'});
  function actualiser(){
    if(!form.checkValidity()){sortie.textContent='Vérifiez les valeurs saisies.';return;}
    const v=Object.fromEntries([...new FormData(form)].map(([k,x])=>[k,Number(x)]));
    v.projets=['a','b','c'].map(k=>({cout:v[k+'c'],valeur:v[k+'v'],jours:v[k+'j'],experts:v[k+'e']}));
    try{
      const {a,branches,valeur}=arbitrer35(v);
      sortie.textContent=['Période 1 · '+a.nom+' · '+euro(a.cout),
        ...branches.map(b=>'Période 2 · '+(b.finance?'avec':'sans')+' versement'+
          (a.m&1?(b.decalage?', retard':', à temps'):'')+' ('+(b.proba/100).toLocaleString('fr-FR')+' %) · '+b.nom+' · net cumulé '+euro(b.net)),
        'Gain net espéré · '+euro(valeur/10000),
        'Gain minimal sur les branches possibles · '+euro(Math.min(...branches.map(b=>b.net)))].join('\n');
    }catch(e){sortie.textContent=e.message;}
  }
  form.oninput=actualiser;
  form.onreset=()=>setTimeout(actualiser,0);
  form.onsubmit=e=>e.preventDefault();
  actualiser();
}
