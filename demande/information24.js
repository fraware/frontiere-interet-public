"use strict";
// La même perturbation relative s'applique aux deux projets pour un poste donné.
function valeurInformation(base, projets, marge, calculer) {
  const centre = marge.centre / 100;
  const stress = marge.stress / 100;
  const couts = [[-1,(1-centre)/2],[0,centre],[1,(1-centre)/2]];
  const dimensions = [couts,couts,couts,couts,[[0,1-stress],[1,stress]]];
  const totaux = [0,0,0], groupes = dimensions.map(()=>new Map());
  const scenarios=[];
  let masse = 0, apres = 0;
  function combiner(etats, poids) {
    if (!poids) return;
    if (etats.length < dimensions.length) {
      for (const [etat,p] of dimensions[etats.length])
        combiner([...etats,etat],poids*p);
      return;
    }
    const facteur = i=>1+etats[i]*marge.ecart/100;
    const b={...base,prix:base.prix*facteur(0)};
    const r=projets.map(x=>calculer(b,{...x,equipe:x.equipe*facteur(1),
      maintien:x.maintien*facteur(1),depart:x.depart*facteur(2),
      reste:(x.reste||0)*facteur(3),delai:x.delai+etats[4]*marge.retard,
      risque:Math.min(100,x.risque+etats[4]*marge.risque)}));
    const montants=[r[0].ref,r[0].cout,r[1].cout];
    if (!montants.every(Number.isFinite)) throw new Error("Coût invalide");
    scenarios.push({etats,poids,montants});
    masse+=poids;
    apres+=poids*Math.min(...montants);
    montants.forEach((v,i)=>{totaux[i]+=poids*v});
    groupes.forEach((g,j)=>{
      const s=g.get(etats[j])||[0,0,0];
      montants.forEach((v,i)=>{s[i]+=poids*v});
      g.set(etats[j],s);
    });
  }
  combiner([],1);
  if (Math.abs(masse-1)>1e-10) throw new Error("Somme des probabilités invalide");
  const avant=Math.min(...totaux);
  const plafond=Math.max(0,avant-apres);
  const partiels=groupes.map(g=>Math.max(0,avant-Array.from(g.values()).reduce((s,c)=>s+Math.min(...c),0)));
  return {avant,apres,plafond,partiels,totaux,groupes,dimensions,scenarios};
}
if (typeof module!=="undefined") module.exports=valeurInformation;
if (typeof document!=="undefined") {
  const f=document.getElementById("choix"),zone=document.getElementById("valeur");
  const noms=["Prix du contrat","Équipe et maintien","Transition","Prestation résiduelle","Retard et risque"];
  const euro=x=>Math.round(x).toLocaleString("fr-FR")+" €";
  function afficher(){
    zone.replaceChildren();
    if (!f.checkValidity()) return;
    const lire=id=>Object.fromEntries(Array.from(document.getElementById(id).elements,x=>[x.name,x.valueAsNumber]));
    const m={...lire("plage"),...lire("information")};
    const r=valeurInformation(lire("base"),[lire("interne"),lire("mixte")],m,calcul);
    const ligne=(balise,texte)=>{const a=document.createElement(balise);a.textContent=texte;zone.append(a)};
    ligne("h2","Combien consacrer à une meilleure information ?");
    ligne("p","Coût moyen avec un choix fixé aujourd’hui : "+euro(r.avant)+". Avec connaissance parfaite des cinq facteurs avant le choix : "+euro(r.apres)+".");
    ligne("strong","Valeur maximale de l’information complète : "+euro(r.plafond));
    if (typeof evaluerEtudes === "function" && "fidelite" in m) {
      const resultats = evaluerEtudes(r.groupes, r.dimensions, r.totaux, m);
      const options = ["contrat externe", "reprise interne", "solution mixte"];
      const classement = resultats.map((x,i)=>({...x,i})).sort((a,b)=>b.net-a.net);
      const premier = classement[0];
      ligne("h2","Études isolées au tarif commun");
      ligne("strong",premier.net > 0.5
        ? "Priorité à " + classement.filter(x=>premier.net-x.net<0.005).map(x=>noms[x.i]).join(" ou ") + " · gain net attendu de " + euro(premier.net)
        : "Aucune étude isolée ne dégage un gain net supérieur à 0,50 €.");
      ligne("p","Sans étude, choix de coût moyen minimal · "+options[r.totaux.indexOf(r.avant)]+". Frais et attente par étude · "+euro(m.etude+m.attente)+".");
      for (const x of classement) {
        ligne("h3",noms[x.i]);
        ligne("p","Gain attendu avant frais "+euro(x.gain)+" · net "+euro(x.net)+" · plafond avec information parfaite "+euro(r.partiels[x.i]));
        ligne("p",x.choix.map(c=>{
          const etat=x.i===4?(c.etat?"Retard":"Sans retard"):["Bas","Central","Haut"][c.etat+1];
          return etat+" → "+c.options.map(j=>options[j]).join(" ou ");
        }).join(" · "));
      }
      ligne("p","Les choix s’appliquent si le résultat arrive à temps. Les gains sont non cumulables. Une valeur négative indique que les frais dépassent le bénéfice attendu.");
      return;
    }
    const ordre=noms.map((nom,i)=>({nom,v:r.partiels[i]})).sort((a,b)=>b.v-a.v);
    for(const x of ordre)ligne("p",x.nom+" · "+euro(x.v)+" au maximum"+(m.etude>x.v+1e-6?" · étude trop coûteuse à elle seule":""));
    ligne("p",ordre[0].v<0.5?"Aucun facteur isolé ne vaut un euro après arrondi.": "À documenter en premier si les coûts d’enquête sont égaux : "+ordre[0].nom.toLowerCase()+".");
    ligne("p","Les plafonds ne s’additionnent pas. Une étude imparfaite vaut au plus le plafond correspondant. Déduire son coût et celui du délai avant de commander l’étude.");
  }
  for(const event of ["change","input"]) f.addEventListener(event,afficher);
  f.addEventListener("reset",()=>setTimeout(afficher,0));
  afficher();
}
