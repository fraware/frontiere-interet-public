"use strict";

/**
 * Une étude révèle la vraie classe avec probabilité q, sinon un tirage
 * indépendant du même a priori. Chaque vecteur est déjà pondéré par P(classe).
 * Aucun arrondi avant le choix de l'option et la comparaison des études.
 */
function evaluerEtudes(groupes, dimensions, totaux, hypotheses) {
  const { fidelite, exploitation, etude, attente } = hypotheses;
  if (![fidelite, exploitation].every(v => Number.isFinite(v) && v >= 0 && v <= 100) ||
      ![etude, attente].every(v => Number.isFinite(v) && v >= 0)) {
    throw new RangeError("Paramètres d’étude invalides");
  }
  const q = fidelite / 100;
  const avant = Math.min(...totaux);
  return groupes.map((g, i) => {
    let apres = 0;
    const choix = [];
    for (const [etat, p] of dimensions[i]) {
      if (!p) continue;
      const couts = totaux.map((t, j) => q * g.get(etat)[j] + (1 - q) * p * t);
      const minimum = Math.min(...couts);
      apres += minimum;
      choix.push({etat, p, options:couts.flatMap((v,j) => v - minimum < 1e-7 ? [j] : [])});
    }
    const gain = Math.max(0, avant - apres) * exploitation / 100;
    return {gain, net:gain - etude - attente, choix};
  });
}
if (typeof module !== "undefined") module.exports = evaluerEtudes;
