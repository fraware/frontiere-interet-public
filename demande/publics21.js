'use strict';
// Les taux de l'enquête sont des repères descriptifs, indépendants du marché examiné.
function orientation(publicVise,h,c,monnaie){
 const seuil=c.seuil===null?'Aucun seuil fini sur la période':('Seuil annuel de '+monnaie(c.seuil));
 const bascule=h.delai+h.parallele;
 switch(publicVise){
 case 'Direction':
  return (c.gain>0?'Autoriser une préparation réversible.':'Maintenir la prestation dans les conditions simulées.')+' '+seuil+'. Avant engagement, faire confirmer le prix résiliable, le coût de sortie et le niveau de service minimal.';
 case 'Administration':
  return 'Réserver '+monnaie(h.recrutement+h.transition)+' pour le lancement si le recrutement aboutit. '+(bascule>=12*h.ans||h.echec===100?'Aucune économie externe attendue sur la période.':'Premières économies externes au mois '+(bascule+1)+' en cas de succès. Prévoir une recette contradictoire avant la bascule.')+' Documenter le transfert, tester la restauration des données et fixer les conditions de retour au prestataire. En cas d’échec, plafonner les engagements perdus à '+monnaie(c.perte)+' selon le scénario.';
 case 'Entreprise':
  return 'Comparer une offre à service constant au coût évitable de '+monnaie(h.prix)+' par an supposé par l’acheteur. '+seuil+' pour son arbitrage interne. Ce seuil ne renseigne ni sur le budget disponible ni sur le prix des concurrents. Chiffrer séparément la transition, la documentation et la réversibilité. Vérifier les dates et les lots dans les avis avant toute réponse.';
 default:throw Error('Destinataire inconnu');
 }
}
if(typeof module!=='undefined')module.exports={orientation};
