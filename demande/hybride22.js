"use strict";
function calcul(
  { prix, ans, taux },
  { equipe, maintien, reste = 0, depart, delai, double, risque },
) {
  const poids = (n) =>
    taux === 0
      ? n / 12
      : -Math.expm1((-n * Math.log1p(taux / 100)) / 12) /
        (12 * Math.expm1(Math.log1p(taux / 100) / 12));
  const h = 12 * ans,
    p = risque / 100,
    total = poids(h),
    ref = prix * total;
  const actifs = total - poids(Math.min(delai, h));
  const evites = delai + double >= h ? 0 : total - poids(delai + double);
  const fixe = depart + (1 - p) * actifs * (equipe + maintien + reste);
  return {
    ref,
    cout: ref + fixe - (1 - p) * prix * evites,
    seuil: p === 1 || !evites ? null : fixe / ((1 - p) * evites),
  };
}
if (typeof module !== "undefined") module.exports = calcul;
if (typeof document !== "undefined") {
  const el = (id) => document.getElementById(id);
  function champ(zone, nom, texte, valeur, max = 1e10, min = 0, pas = 1) {
    const label = document.createElement("label"),
      input = document.createElement("input");
    label.textContent = texte;
    Object.assign(input, {
      type: "number",
      name: nom,
      defaultValue: valeur,
      required: true,
      min,
      max,
      step: pas,
    });
    label.append(input);
    el(zone).append(label);
  }
  champ("base", "prix", "Contrat complet par an (€)", 240000);
  champ("base", "ans", "Horizon (années)", 5, 30, 1);
  champ("base", "taux", "Actualisation annuelle (%)", 3, 100, 0, 0.01);
  for (const z of ["interne", "mixte"]) {
    const mix = z === "mixte";
    champ(z, "equipe", "Équipe chargée par an (€)", mix ? 90000 : 165000);
    champ(
      z,
      "maintien",
      "Maintien annuel hors équipe (€)",
      mix ? 12000 : 20000,
    );
    if (mix) champ(z, "reste", "Prestation résiduelle par an (€)", 95000);
    champ(
      z,
      "depart",
      "Frais initiaux irrécupérables (€)",
      mix ? 32000 : 65000,
    );
    champ(z, "delai", "Délai avant reprise (mois)", mix ? 4 : 8, 360);
    champ(z, "double", "Chevauchement (mois)", mix ? 1 : 2, 360);
    champ(z, "risque", "Échec du recrutement (%)", mix ? 10 : 20, 100, 0, 0.01);
  }
  const valeurs = (id) =>
    Object.fromEntries(
      Array.from(el(id).elements, (x) => [x.name, x.valueAsNumber]),
    );
  const eur = (x) =>
    x === null ? "Aucun" : Math.round(x).toLocaleString("fr-FR") + " €";
  function afficher() {
    const out = el("resultats");
    if (!el("choix").checkValidity()) {
      out.textContent = "Corrigez les valeurs manquantes ou hors limites.";
      return;
    }
    const base = valeurs("base");
    const lignes = ["interne", "mixte"].map((z, i) => {
      const x = valeurs(z);
      return {
        nom: i ? "Hybride" : "Interne",
        ...calcul(base, x),
        degrade: calcul(base, {
          ...x,
          delai: x.delai + 3,
          risque: Math.min(100, x.risque + 10),
        }).cout,
      };
    });
    const ref = lignes[0].ref;
    lignes.unshift({ nom: "Externe", cout: ref, degrade: ref, seuil: null });
    function meilleur(k) {
      const m = Math.min(...lignes.map((l) => l[k]));
      return lignes
        .filter((l) => Math.round(l[k]) === Math.round(m))
        .map((l) => l.nom)
        .join(" et ");
    }
    out.innerHTML =
      "<h2>Coûts actualisés sur " +
      base.ans +
      " an(s)</h2><table><thead><tr><th>Mode</th><th>Espérance</th><th>Économie</th><th>Dégradé</th><th>Seuil annuel</th></tr></thead><tbody>" +
      lignes
        .map(
          (l, i) =>
            "<tr><th scope='row'>" +
            l.nom +
            "</th><td>" +
            eur(l.cout) +
            "</td><td>" +
            eur(ref - l.cout) +
            "</td><td>" +
            eur(l.degrade) +
            "</td><td>" +
            (i ? eur(l.seuil) : "—") +
            "</td></tr>",
        )
        .join("") +
      "</tbody></table><p>Au coût le plus bas dans les hypothèses saisies, on trouve <b>" +
      meilleur("cout") +
      "</b>. En scénario dégradé, on trouve <b>" +
      meilleur("degrade") +
      "</b>. Une économie négative désigne un surcoût.</p>";
  }
  el("choix").oninput = afficher;
  el("choix").onreset = () => setTimeout(afficher, 0);
  el("choix").onsubmit = (e) => e.preventDefault();
  el("papier").onclick = () => {
    if (el("choix").reportValidity()) window.print();
  };
  afficher();
}
