/* Three indivisible projects. Funding is observed only after the first decision. */
function planifier34({projets, budget, renfort, chance, jours1, jours2}) {
  const valid = x => Number.isSafeInteger(x) && x >= 0 && x <= 1e9;
  if (![budget, renfort, chance, jours1, jours2].every(valid) || chance > 100 ||
      projets.length !== 3 || !projets.every(p => [p.cout,p.jours,p.valeur].every(valid)))
    throw new RangeError("Entrez des nombres entiers positifs ou nuls dans les limites indiquées.");
  const choix = [];
  for (let masque=0; masque<8; masque++) {
    const ids = projets.map((_,i)=>i).filter(i=>masque & (1<<i));
    const somme = cle => ids.reduce((v,i)=>v+projets[i][cle],0);
    choix.push({masque, cout:somme('cout'), jours:somme('jours'),
      gain:somme('valeur')-somme('cout'), nom:ids.map(i=>['A','B','C'][i]).join(' + ') || 'Aucun'});
  }
  // C depends on A being finished at the start of the period.
  const possible = (x,avant,argent,jours) => !(x.masque & avant) &&
    (!(x.masque & 4) || (avant & 1)) && x.cout<=argent && x.jours<=jours;
  let meilleur;
  for (const x of choix.filter(x=>possible(x,0,budget,jours1))) {
    const suite = ajout => choix.filter(y=>possible(y,x.masque,budget-x.cout+ajout,jours2))
      .sort((a,b)=>b.gain-a.gain || a.cout-b.cout || a.jours-b.jours)[0];
    const sans=suite(0), avec=suite(renfort);
    const centimes=100*x.gain+(100-chance)*sans.gain+chance*avec.gain;
    if (!meilleur || centimes>meilleur.centimes ||
      (centimes===meilleur.centimes && x.cout<meilleur.x.cout)) meilleur={x,sans,avec,centimes};
  }
  return meilleur;
}
if (typeof module!=='undefined') module.exports=planifier34;
else {
  const form=document.querySelector('#capacite34');
  const sortie=form.querySelector('output');
  const euro=n=>n.toLocaleString('fr-FR',{style:'currency',currency:'EUR'});
  function ajuster(){
    if(!form.checkValidity()){sortie.textContent='Vérifiez les valeurs saisies.';return;}
    const v=Object.fromEntries([...new FormData(form)].map(([k,x])=>[k,Number(x)]));
    v.projets=['a','b','c'].map(k=>({cout:v[k+'c'],valeur:v[k+'v'],jours:v[k+'j']}));
    const {x,sans,avec,centimes}=planifier34(v);
    const ligne=y=>y.nom+' ('+y.jours+' j, '+euro(y.cout)+')';
    sortie.textContent=['Période 1 · '+ligne(x),
      v.chance<100?'Période 2 sans versement · '+ligne(sans):'',
      v.chance>0?'Période 2 avec versement · '+ligne(avec):'',
      'Gain net espéré · '+euro(centimes/100)].filter(Boolean).join('\n');
  }
  form.oninput=ajuster;
  form.onreset=()=>setTimeout(ajuster,0);
  form.onsubmit=e=>e.preventDefault();
  ajuster();
}
