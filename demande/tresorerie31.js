"use strict";
// Les comptes sont tenus en 1/1200 euro pour ne pas arrondir les douzièmes.
function simuler31({prix,credits,taux,mois,hausse,proba,stock,flux,modes}){
  const n=prix.length;
  const valide=x=>Number.isSafeInteger(x)&&x>=0&&x<=1e10;
  if(n<1||n>30||credits.length!==n||modes.length!==2||
    ![...prix,...credits,mois,hausse,proba,stock,flux].every(valide)||
    mois>=12*n||hausse>300||proba>100||!Number.isFinite(taux)||taux<0||taux>100)
    throw RangeError("Paramètres de trésorerie invalides");
  for(const x of modes)if(![x.depart,x.equipe,x.maintien,x.reste??0,x.delai,x.double].every(valide)||
    !Number.isFinite(x.risque)||x.risque<0||x.risque>100)throw RangeError("Mode invalide");
  const options=[null,...modes];
  function chemin(x,choc,echec){
    let caisse=stock*1200,minimum=caisse,cumul=0,cout=0;
    for(let i=0;i<12*n;i++){
      const an=Math.floor(i/12);
      if(i%12===0)cumul=0;
      const frais=x&&i===mois?x.depart*1200:0;
      caisse-=frais;
      minimum=Math.min(minimum,caisse);
      const age=i-mois;
      const actif=x&&!echec&&age>=x.delai;
      const tarif=prix[an]*(100+(choc&&age>=0?hausse:0));
      const facture=(actif&&age>=x.delai+x.double?0:tarif)+
        (actif?100*(x.equipe+x.maintien+(x.reste??0)):0);
      cumul+=frais+facture;
      caisse+=1200*flux-facture;
      minimum=Math.min(minimum,caisse);
      if(cumul>1200*credits[an]||minimum<0)
        return {obstacle:cumul>1200*credits[an]?"crédits":"trésorerie",mois:i+1};
      cout+=(frais*(1+taux/100)**(-i/12)+facture*(1+taux/100)**(-(i+1)/12))/1200;
    }
    return {cout,minimum:minimum/1200};
  }
  const scenarios=[100-proba,proba].map((poids,choc)=>{
    const plans=options.map((x,k)=>{
      const nom=["Contrat","Interne","Mixte"][k];
      if(x&&mois+x.delai>=12*n)return {nom,obstacle:"reprise hors horizon"};
      const p=x?x.risque/100:0;
      const a=p<1?chemin(x,choc,false):null,b=p>0?chemin(x,choc,true):null;
      for(const r of [a,b])if(r?.obstacle)return {nom,obstacle:r.obstacle,mois:r.mois};
      return {nom,cout:(1-p)*(a?.cout??0)+p*(b?.cout??0),minimum:Math.min(a?.minimum??Infinity,b?.minimum??Infinity)};
    });
    const meilleur=plans.filter(x=>!x.obstacle).sort((a,b)=>a.cout-b.cout)[0];
    return {poids,choc,plans,meilleur};
  }).filter(x=>x.poids);
  if(scenarios.some(s=>!s.meilleur))return {scenarios};
  const adaptatif=scenarios.reduce((t,s)=>t+s.poids*s.meilleur.cout/100,0);
  const fixes=options.map((_,k)=>scenarios.reduce((t,s)=>t+s.poids*(s.plans[k].cout??Infinity)/100,0));
  const fixe=Math.min(...fixes);
  return {scenarios,adaptatif,gain:Number.isFinite(fixe)?Math.max(0,fixe-adaptatif):null};
}
if(typeof module!=="undefined")module.exports=simuler31;
if(typeof document!=="undefined"){
  const f=document.getElementById("choix"),zone=document.getElementById("bilan31");
  const val=k=>f.elements[k].valueAsNumber;
  const euros=x=>x.toLocaleString("fr-FR",{style:"currency",currency:"EUR"});
  const lire=id=>Object.fromEntries(Array.from(document.getElementById(id).elements,x=>[x.name,x.valueAsNumber]));
  function texte(s){const p=document.createElement("p");p.textContent=s;zone.append(p)}
  function afficher(){
    zone.replaceChildren();
    if(!f.checkValidity())return;
    const b=lire("base"),mois=val("mois31");
    if(mois>=12*b.ans){texte("La révision doit précéder la fin du dernier exercice.");return}
    const serie=(k,v)=>Array.from({length:b.ans},(_,i)=>f.elements[k+i].value===""?v:val(k+i));
    const r=simuler31({prix:serie("tarif",b.prix),credits:serie("credit",350000),taux:b.taux,mois,
      hausse:val("hausse31"),proba:val("proba31"),stock:val("stock31"),flux:val("flux31"),modes:[lire("interne"),lire("mixte")]});
    for(const s of r.scenarios){
      const titre=s.choc?"Avec hausse":"Sans hausse";
      texte(titre+" · "+(s.meilleur?s.meilleur.nom+" au mois "+(mois+1)+" · trésorerie minimale "+euros(s.meilleur.minimum):"aucun plan finançable"));
      for(const p of s.plans)if(p.obstacle)texte(p.nom+" · "+p.obstacle+(p.mois?" au mois "+p.mois:""));
    }
    if(r.adaptatif!==undefined)texte("Coût actualisé attendu "+euros(r.adaptatif)+" · "+(r.gain===null?"Aucun choix fixe finançable dans les deux cas.":"Gain du choix après observation "+euros(r.gain)+" par rapport au meilleur choix fixé à l’avance pour le même mois."));
  }
  f.addEventListener("input",afficher);f.addEventListener("reset",()=>setTimeout(afficher,0));afficher();
}
