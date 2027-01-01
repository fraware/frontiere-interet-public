'use strict';
// Coûts entiers, pondération exacte en centièmes à chaque étage.
function plan37(x) {
  const bornes={h:8,stock:10,besoin:10,risque:100,gain:10,usure:10,prix:1000000,perte:1000000,credit:80000000};
  for (const [k,max] of Object.entries(bornes)) {
    if (!Number.isInteger(x[k]) || x[k]<0 || x[k]>max || (k==='h' && !x.h))
      throw RangeError('Valeur entière hors limites ou absente pour '+k+'.');
  }
  const {h,stock,besoin,risque,gain,usure,prix,perte,credit}=x;
  const memo=new Map(), p=BigInt(risque);
  function opt(n,s,b,gel) {
    if (!n) return {total:0n};
    const cle=[n,s,b,gel].join('/');
    if (memo.has(cle)) return memo.get(cle);
    let best;
    for(let a=0;a<=(gel?0:10-s) && a*prix<=b;a++) {
      const t=s+a, reste=b-a*prix;
      const actif=opt(n-1,Math.min(10,t+(t && besoin ? gain : 0)),reste,gel);
      const repos=opt(n-1,Math.max(0,t-usure),reste,gel);
      const poids=100n**BigInt(n-1);
      const total=poids*(100n*BigInt(a*prix)+p*BigInt(perte*Math.max(0,besoin-t)))+
          p*actif.total+(100n-p)*repos.total;
      if (!best || total<best.total) best={total,a,actif,repos,s,b};
    }
    memo.set(cle,best);
    return best;
  }
  const politique=opt(h,stock,credit,false), temoin=opt(h,stock,credit,true).total;
  return {politique,temoin,den:100n**BigInt(h)};
}
if (typeof module!=='undefined') module.exports=plan37;
if (typeof document!=='undefined') {
  const f=document.getElementById('apprentissage37'), o=f.querySelector('output');
  function calcul() {
    try {
      const x=Object.fromEntries([...new FormData(f)].map(([k,v])=>[k,v===''?NaN:Number(v)]));
      const {politique:q,temoin,den}=plan37(x);
      const eur=v=>(Number((100n*v+den/2n)/den)/100).toLocaleString('fr-FR',{style:'currency',currency:'EUR'});
      const lines=[`Former maintenant pour ajouter ${q.a} jour(s) de capacité, soit ${eur(BigInt(q.a*x.prix)*den)}.`,
        `Coût moyen sur l’horizon avec formation optimale ∙ ${eur(q.total)}`,
        `Sans formation ∙ ${eur(temoin)}. Gain attendu ∙ ${eur(temoin-q.total)}.`];
      if (x.h>1) {
        for(const [titre,branche,proba] of [['Si le besoin survient',q.actif,x.risque],['Sinon',q.repos,100-x.risque]]) {
          if (proba) lines.push(`${titre==='Sinon' && !x.risque?'Sans demande':titre}, période 2 ∙ ${branche.s} j disponibles, ajouter ${branche.a} j.`);
        }
      }
      o.textContent=lines.join('\n');
    } catch (e) {o.textContent=e.message;}
  }
  f.addEventListener('input',calcul);
  f.addEventListener('reset',()=>setTimeout(calcul,0));
  f.addEventListener('submit',e=>e.preventDefault());
  calcul();
}
