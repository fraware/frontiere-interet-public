"use strict";
// Deux diagnostics conditionnellement indépendants. Les masses entières des
// branches conservent le même dénominateur 100^3, même en cas d'arrêt anticipé.
function choisir32({prior, precision, etude, capital, gain, perte, caisse, apport, plafond, retard}) {
  const valeurs = [prior,precision,etude,capital,gain,perte,caisse,apport,plafond,retard];
  if (!valeurs.every(x=>Number.isSafeInteger(x) && x>=0 && x<=1e8)
      || prior>100 || precision>100 || precision<50) throw RangeError("Hypothèses invalides");

  function calcul(oui, non, chemin) {
    const n=chemin.length, poids=oui+non;
    // Un crédit ouvert reste disponible sur l'ensemble des trois dates.
    const disponible=Math.min(plafond,caisse+n*apport)-chemin.replaceAll("·","").length*etude;
    const lancement=oui*gain-non*perte;
    let action="Renoncer", valeur=0, suite=[];
    if (capital<=disponible && lancement>0) {
      action="Engager"; valeur=lancement;
    }
    const direct=valeur;
    if (n<2) {

      let attente=-retard*poids;
      // Attendre sans étude ne change pas la probabilité.
      const report=calcul(oui,non,chemin+"·");
      attente+=report.valeur;
      if (attente>valeur) {
        action="Attendre"; valeur=attente; suite=report.plan;
      }
    }
    if(n<2 && etude<=disponible) {
      const suitePossible=[];
      let enquete=-(retard+etude)*poids;
      for(const [s,p] of [["+",precision],["−",100-precision]]) {
        const a=oui/100*p, b=non/100*(100-p);
        if (!a && !b) continue;
        const r=calcul(a,b,chemin+s);
        enquete+=r.valeur;
        suitePossible.push(...r.plan);
      }
      if(enquete>valeur) {
        action="Étudier"; valeur=enquete; suite=suitePossible;
      }
    }
    const ligne={chemin,action,disponible,probabilite:oui/poids,valeur:valeur/poids};
    return {valeur,direct,plan:[ligne,...suite]};
  }
  const r=calcul(10000*prior,10000*(100-prior),"");
  return {plan:r.plan,net:r.valeur/1e6,surplus:(r.valeur-r.direct)/1e6};
}
if(typeof module!=="undefined") module.exports=choisir32;
if(typeof document!=="undefined"){
  const cadre=document.querySelector("#financement32"), sortie=document.querySelector("#decision32");
  const euro=x=>x.toLocaleString("fr-FR",{style:"currency",currency:"EUR"});
  function actualiser(){
    const champs=[...cadre.querySelectorAll("input")];
    if(champs.some(c=>!c.validity.valid)){
      sortie.textContent="Renseignez chaque hypothèse dans les limites indiquées."; return;
    }
    const r=choisir32(Object.fromEntries(champs.map(c=>[c.name.slice(0,-2),c.valueAsNumber])));
    sortie.textContent="Valeur nette attendue de la stratégie "+euro(r.net)+
      ". Gain face au meilleur choix immédiat "+euro(r.surplus)+".";
    for(const x of r.plan){
      const p=document.createElement("p");
      p.textContent=(x.chemin?"Étape "+x.chemin.length+" ("+x.chemin+")":"Aujourd’hui")+
        " — "+x.action+". Probabilité favorable "+(100*x.probabilite).toFixed(1).replace(".",",")+
        " %. Financement disponible "+euro(x.disponible)+".";
      sortie.append(p);
    }
  }
  cadre.addEventListener("input",actualiser);
  cadre.closest("form").addEventListener("reset",()=>setTimeout(actualiser,0));
  actualiser();
}
