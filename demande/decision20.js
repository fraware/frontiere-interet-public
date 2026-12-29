'use strict';
// Flux différentiels face au maintien intégral du prestataire.
function scenario({poste,effectif,maintien,transition,ans,taux,prix,delai,recrutement,echec,parallele,perdu}) {
  const valeurs=[poste,effectif,maintien,transition,ans,taux,prix,delai,recrutement,echec,parallele,perdu];
  if(valeurs.some(x=>!Number.isFinite(x)||x<0)||Math.max(echec,perdu,taux)>100||
     ![delai,parallele,ans].every(Number.isInteger)||ans<1||ans>30||!effectif)throw Error('Paramètres invalides');
  const p=echec/100,interne=poste*effectif+maintien,perte=recrutement+transition*perdu/100;
  let facteur=0,double=0,retour=null,succes,gain;
  for(let an=1;an<=ans;an++) {
    const part=depart=>Math.min(12,Math.max(0,12*an-depart))/12/(1+taux/100)**an;
    const seul=part(delai+parallele);
    facteur+=seul;
    double+=(part(delai)-seul)*interne;
    succes=(prix-interne)*facteur-double-transition-recrutement;
    gain=(1-p)*succes-p*perte;
    if(gain>0 && retour===null)retour=an;
  }
  const exposition=(1-p)*facteur;
  const seuil=exposition?interne+((1-p)*(double+transition+recrutement)+p*perte)/exposition:null;
  const limite=succes>0?100*(succes/(succes+perte)):null;
  if([gain,seuil,succes,perte,double,limite].some(x=>x!==null&&!Number.isFinite(x)))throw Error('Montant hors limites');
  return {gain,seuil,retour,succes,perte,double,limite};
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
