'use strict';
// Deux projets se disputent les mêmes jours disponibles. Pertes linéaires.
// Probabilités en dix-millièmes. Toutes les valeurs pondérées restent entières.
function reserve36(v) {
  for (const [k,limite] of Object.entries({pa:100,pb:100,commun:100,ja:365,jb:365,
    la:1000000,lb:1000000,libres:730,plafond:730,prix:1000000,budget:100000000})) {
    if (!Number.isSafeInteger(v[k]) || v[k]<0 || v[k]>limite) throw RangeError('Valeur hors limites.');
  }
  const a=v.pa*100,b=v.pb*100,bas=Math.max(0,a+b-10000),haut=Math.min(a,b);
  if (100*v.commun<bas || 100*v.commun>haut)
    throw RangeError('La probabilité simultanée doit être comprise entre '+bas/100+' et '+haut/100+' %.');
  const max=Math.min(v.plafond,v.ja+v.jb,v.prix?Math.floor(v.budget/v.prix):730);
  function choix(j) {
    const dispo=j+v.libres;
    const A=Math.max(0,v.ja-dispo)*v.la,B=Math.max(0,v.jb-dispo)*v.lb;
    const premier=v.la>=v.lb?v.ja:v.jb;
    const ensemble=Math.max(0,premier-dispo)*Math.max(v.la,v.lb)
      +Math.min(v.ja+v.jb-premier,Math.max(0,v.ja+v.jb-dispo))*Math.min(v.la,v.lb);
    const perte=q=>(a-q)*A+(b-q)*B+q*ensemble;
    const cout=q=>perte(q)+j*v.prix*10000;
    return {j,cout,perte,pire:Math.max(cout(bas),cout(haut))};
  }
  const options=Array.from({length:max+1},(_,i)=>choix(i));
  // Objectif affine en probabilité conjointe, le pire est à une extrémité.
  const minimum=f=>options.reduce((x,y)=>f(x)<=f(y)?x:y);
  function cas(q) {
    const r=minimum(x=>x.cout(q));
    return {q,j:r.j,depense:r.j*v.prix,cout:r.cout(q),gain:options[0].cout(q)-r.cout(q)};
  }
  const robuste=minimum(x=>x.pire);
  return {base:cas(v.commun*100),indep:cas(v.pa*v.pb),bas:cas(bas),haut:cas(haut),
    robuste:{j:robuste.j,pire:robuste.pire,gain:options[0].pire-robuste.pire}};
}
if(typeof module!=='undefined') module.exports=reserve36;
else {
  const f=document.querySelector('#reserve36'),o=f.querySelector('output');
  const euros=x=>(x/10000).toLocaleString('fr-FR',{style:'currency',currency:'EUR'});
  function calcul(){
    if(!f.checkValidity()){o.textContent='Complétez tous les champs avec des entiers dans les limites indiquées.';return;}
    try {
      const r=reserve36(Object.fromEntries([...new FormData(f)].map(([k,v])=>[k,Number(v)])));
      const ligne=(nom,x)=>nom+' ('+(x.q/100).toLocaleString('fr-FR')+' %) · '+x.j+' j · économie nette '+euros(x.gain);
      o.textContent=[ligne('Hypothèse choisie',r.base),
        'Réservation ferme '+euros(r.base.depense*10000)+' · coût total espéré '+euros(r.base.cout),
        ligne('Indépendance',r.indep),ligne('Coïncidence minimale',r.bas),ligne('Coïncidence maximale',r.haut),
        'Si le lien est inconnu, réserver '+r.robuste.j+' j minimise le pire coût espéré ('+euros(r.robuste.pire)+').',
        'Réduction du pire coût espéré par rapport à zéro réserve · '+euros(r.robuste.gain)].join('\n');
    }catch(e){o.textContent=e.message;}
  }
  f.oninput=calcul;f.onreset=()=>setTimeout(calcul,0);f.onsubmit=e=>e.preventDefault();calcul();
}
