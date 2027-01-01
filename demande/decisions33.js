"use strict";
// À chaque date la décision précède les deux tirages. Les masses non normalisées
// sont entières, ce qui conserve les égalités, même sur les chemins improbables.
function choisir33(o) {
  const champs=["prior","precision","etude","capital","gain","perte","caisse","apport","plafond","retard","copie","financement"];
  if(!champs.every(k=>Number.isSafeInteger(o[k]) && o[k]>=0 && o[k]<=1e8) ||
    ["prior","precision","copie","financement"].some(k=>o[k]>100) || o.precision<50)
    throw RangeError("Hypothèses invalides");
  const {prior,precision,etude,capital,gain,perte,caisse,apport,plafond,retard,copie,financement}=o;
  function calcul(oui,non,n,liquide,credits,signal,chemin) {
    const masse=oui+non, disponible=Math.min(liquide,credits);
    const lancement=oui*BigInt(gain)-non*BigInt(perte);
    let valeur=0n, action="Renoncer", suite=[];
    if(capital<=disponible && lancement>0n) {
      valeur=lancement;
      action="Engager";
    }
    const direct=valeur;
    if(n<2) for(const diagnostic of [false,true]) {
      const prix=diagnostic?etude:0;
      if(prix>disponible) continue;
      let futur=-masse*BigInt(prix+retard);
      const plan=[];
      // Avec probabilité copie/100 le second diagnostic répète le premier.
      const taux=signal===null?0:copie;
      function positif(p) {
        return (100-taux)*p+(signal==="+"?100*taux:0);
      }
      const a=positif(precision), b=positif(100-precision);
      const issues=diagnostic?[["+",a,b],["−",10000-a,10000-b]]:[["·",10000,10000]];
      for(const [s,u,v] of issues) for(const [verse,q] of [[true,financement],[false,100-financement]]) {
        const y=oui/1000000n*BigInt(u*q), z=non/1000000n*BigInt(v*q);
        if(y+z===0n) continue;
        const libelle=s+(verse?" reçu":" absent");
        const r=calcul(y,z,n+1,liquide-prix+(verse?apport:0),credits-prix,
          diagnostic?s:signal,chemin.concat(libelle));
        futur+=r.valeur;
        plan.push(...r.plan);
      }
      if(futur>valeur) {
        valeur=futur;
        action=diagnostic?"Étudier":"Attendre";
        suite=plan;
      }
    }
    return {valeur,direct,plan:[{action,chemin,disponible,probabilite:Number(oui)/Number(masse),
      poids:Number(masse)/1e14},...suite]};
  }
  const r=calcul(BigInt(prior)*1000000000000n,BigInt(100-prior)*1000000000000n,0,caisse,plafond,null,[]);
  return {plan:r.plan,net:Number(r.valeur)/1e14,surplus:Number(r.valeur-r.direct)/1e14};
}
if(typeof module!=="undefined") module.exports=choisir33;
if(typeof document!=="undefined"){
  const cadre=document.querySelector("#financement33"), sortie=document.querySelector("#decision33");
  const euro=x=>x.toLocaleString("fr-FR",{style:"currency",currency:"EUR"});
  const pct=x=>(100*x).toFixed(1).replace(".",",")+" %";
  function actualiser(){
    const champs=[...cadre.querySelectorAll("input")];
    if(champs.some(c=>!c.validity.valid)){
      sortie.textContent="Renseignez chaque hypothèse dans les limites indiquées."; return;
    }
    const o=Object.fromEntries(champs.map(c=>[c.name.slice(0,-2),c.valueAsNumber]));
    const r=choisir33(o);
    const ref=choisir33({...o,copie:0,financement:100});
    sortie.textContent="Valeur nette attendue "+euro(r.net)+". Gain face au meilleur choix immédiat "+
      euro(r.surplus)+". Avec des diagnostics indépendants et des encaissements certains, la valeur serait de "+euro(ref.net)+".";
    for(const x of r.plan){
      const p=document.createElement("p");
      p.textContent=(x.chemin.length?"Étape "+x.chemin.length+" ("+x.chemin.join(" puis ")+", probabilité "+pct(x.poids)+")":"Aujourd’hui")+
        " — "+x.action+". Probabilité favorable "+pct(x.probabilite)+". Financement disponible "+euro(x.disponible)+".";
      sortie.append(p);
    }
  }
  cadre.addEventListener("input",actualiser);
  cadre.closest("form").addEventListener("reset",()=>setTimeout(actualiser,0));
  actualiser();
}
