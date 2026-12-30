"use strict";
// Reprendre les valeurs du formulaire via une exportation contrôlée dans le navigateur.
const fs=require("node:fs");
const valeur=require("../demande/information24.js");
const evaluer=require("../demande/etudes25.js");
const calcul=require("../demande/hybride22.js");
const defaut=JSON.parse(fs.readFileSync("demande/defaut25.json","utf8"));
const m={...defaut.plage,...defaut.information};
const r=valeur(defaut.base,[defaut.interne,defaut.mixte],m,calcul);
const noms=["contrat","équipe et maintien","transition","prestation résiduelle","retard et risque"];
const lignes=["signal_pct;facteur;gain_avant_frais;gain_net;plafond_parfait"];
for(let fidelite=0;fidelite<=100;fidelite++){
  const t=evaluer(r.groupes,r.dimensions,r.totaux,{...m,fidelite});
  t.forEach((v,i)=>lignes.push([fidelite,noms[i],v.gain.toFixed(2),v.net.toFixed(2),r.partiels[i].toFixed(2)].join(";")));
}
fs.writeFileSync("demande/seuils25.csv",lignes.join("\n")+"\n");
