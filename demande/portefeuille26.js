"use strict";
/**
 * Minimise les coûts conditionnels à chaque signal avant de les sommer.
 * Chaque étude livrée révèle sa classe avec probabilité q et tire sinon
 * indépendamment une classe selon la loi initiale. Un retard est observable.
 */
function portefeuilles(r, etudes, budget) {
  const valide = v => Number.isFinite(v) && v >= 0;
  if (!valide(budget) || etudes.length !== 5 || etudes.some(e =>
    ![e.prix,e.attente,e.q,e.p].every(valide) || e.q>1 || e.p>1))
    throw new RangeError("Paramètres du portefeuille invalides");

  // Un nœud contient la masse de coût jointe des trois décisions.
  // La classe manquante (étude non livrée) porte sa propre probabilité.
  function gain(mask) {
    if (!mask) return 0;
    let lignes=r.scenarios.map(s=>({cle:s.etats.join(","),v:s.montants.map(x=>s.poids*x)}));
    for(let i=0;i<5;i++){
      const e=etudes[i];
      const options=mask & (1<<i)
        ? [[null,1-e.p], ...r.dimensions[i].map(([z,p])=>[z,p])] : [[null,1]];
      const sortie=new Map();
      for(const ligne of lignes){
        const cle=ligne.cle.split(",");
        const vrai=Number(cle[i]);
        for(const [z,p] of options){
          const proba=z===null?p:e.p*(e.q*Number(z===vrai)+(1-e.q)*p);
          if(!proba) continue;
          cle[i]=z===null?"?":String(z);
          const id=cle.join(",");
          const v=sortie.get(id)||[0,0,0];
          for(let j=0;j<3;j++) v[j]+=ligne.v[j]*proba;
          sortie.set(id,v);
        }
      }
      lignes=Array.from(sortie,([cle,v])=>({cle,v}));
    }
    const apres=lignes.reduce((s,x)=>s+Math.min(...x.v),0);
    const g=r.avant-apres;
    if(g < -1e-5 || g>r.plafond+1e-5) throw Error("Valeur hors limites");
    return Math.max(0,Math.min(g,r.plafond));
  }
  const tous=[];
  for(let mask=0;mask<32;mask++){
    const indices=etudes.map((_,i)=>i).filter(i=>mask&(1<<i));
    const prix=indices.reduce((s,i)=>s+etudes[i].prix,0);
    const attente=Math.max(0,...indices.map(i=>etudes[i].attente));
    const brut=gain(mask);
    tous.push({mask,indices,prix,attente,brut,net:brut-prix-attente,admis:prix<=budget});
  }
  for(const x of tous) x.interaction=x.brut-x.indices.reduce((s,i)=>s+tous[1<<i].brut,0);
  // Les montants égaux après arrondi au centime sont départagés par prix puis nombre d'études.
  return tous.sort((a,b)=> Math.round(b.net*100)-Math.round(a.net*100) ||
    a.prix-b.prix || a.indices.length-b.indices.length || a.mask-b.mask);
}
if(typeof module!=="undefined") module.exports=portefeuilles;

if(typeof document!=="undefined"){
  const noms=["Prix du contrat","Équipe et maintien","Transition","Prestation résiduelle","Retard et risque"];
  const f=document.getElementById("choix"), zone=document.getElementById("portefeuille");
  const euro=x=>x.toLocaleString("fr-FR",{style:"currency",currency:"EUR"});
  const ligne=(tag,s)=>{const a=document.createElement(tag);a.textContent=s;zone.append(a)};
  const titre=x=>x.indices.map(i=>noms[i]).join(" + ")||"Aucune étude";
  function afficher(){
    zone.replaceChildren();
    if(!f.checkValidity())return;
    const lire=id=>Object.fromEntries(Array.from(document.getElementById(id).elements,x=>[x.name,x.valueAsNumber]));
    const m={...lire("plage"),...lire("information")};
    const r=valeurInformation(lire("base"),[lire("interne"),lire("mixte")],m,calcul);
    const p=lire("budget26");
    const e=noms.map((_,i)=>({prix:p["prix"+i],attente:p["attente"+i],p:p["livraison"+i]/100,q:p["qualite"+i]/100}));
    const tous=portefeuilles(r,e,p.budget);
    const dispo=tous.filter(x=>x.admis), meilleur=dispo[0];
    ligne("h2","Portefeuille recommandé");
    ligne("strong",titre(meilleur)+" · gain net attendu "+euro(meilleur.net));
    ligne("p",dispo.length+" choix admissibles sur 32, y compris le statu quo. Budget disponible après commande "+euro(p.budget-meilleur.prix)+".");
    ligne("p","Bénéfice attendu "+euro(meilleur.brut)+" · factures "+euro(meilleur.prix)+" · attente "+euro(meilleur.attente)+".");
    if(meilleur.indices.length>1) ligne("p","Écart entre le gain commun et la somme des gains isolés "+euro(meilleur.interaction)+".");
    if(!tous[0].admis)ligne("p","Sans plafond, "+titre(tous[0])+" dégagerait "+euro(tous[0].net)+" nets pour "+euro(tous[0].prix)+" de commandes.");
    ligne("h3","Autres choix admissibles, par gain net décroissant");
    if(dispo.length===1)ligne("p","Aucune commande ne rentre dans le budget.");
    for(const x of dispo.slice(1,5))ligne("p",titre(x)+" · "+euro(x.net)+" nets pour "+euro(x.prix)+" de commandes.");
    const bouton=document.createElement("button");
    bouton.type="button";bouton.textContent="Exporter les 32 comparaisons";
    bouton.onclick=()=>{
      const lignes=["Études;Budget;Admissible;Prix;Attente;Gain brut;Gain net;Interaction",...tous.map(x=>[titre(x),p.budget,x.admis?"oui":"non",x.prix,x.attente,...[x.brut,x.net,x.interaction].map(y=>y.toFixed(2).replace(".",","))].join(";"))];
      const lien=document.createElement("a");
      lien.href=URL.createObjectURL(new Blob(["\uFEFF"+lignes.join("\r\n")],{type:"text/csv;charset=utf-8"}));
      lien.download="portefeuilles.csv";lien.click();setTimeout(()=>URL.revokeObjectURL(lien.href),1000);
    };
    zone.append(bouton);
  }
  f.addEventListener("input",afficher);
  f.addEventListener("change",afficher);
  f.addEventListener("reset",()=>setTimeout(afficher,0));
  afficher();
}
