'use strict';
// Une fraction de la première année est couverte par le prestataire sortant.
function scenario({poste,effectif,maintien,transition,ans,taux,prix,delai,recrutement}) {
  let facteur=0,retour=null;
  const marge=prix-poste*effectif-maintien, initial=transition+recrutement;
  for(let an=1;an<=ans;an++) {
    const mois=Math.min(12,Math.max(0,12*an-delai));
    facteur+=mois/12/(1+taux/100)**an;
    if(mois && retour===null && marge*facteur>=initial)retour=an;
  }
  const gain=marge*facteur-initial;
  const seuil=facteur?poste*effectif+maintien+initial/facteur:null;
  if(!Number.isFinite(gain)||(seuil!==null&&!Number.isFinite(seuil)))throw Error('Montant hors limites');
  return {gain,seuil,retour};
}
function variations(base) {
  const essais=[];
  for(const mois of new Set([Math.max(0,base.delai-6),base.delai,base.delai+6]))
    for(const coefficient of [.75,1,1.25])
      for(const charge of [.90,1,1.10]){
        const cas={...base,delai:mois,transition:base.transition*coefficient,poste:base.poste*charge};
        essais.push({...cas,...scenario(cas)});
      }
  return essais;
}
if(typeof module!=='undefined')module.exports={scenario,variations};
