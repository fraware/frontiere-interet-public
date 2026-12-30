"use strict";
// Un même prix annuel est appliqué aux trois organisations de chaque scénario.
function sensibilite(base, options, ecart, retard, risque, calculer) {
  const noms = ["Externe", "Interne", "Hybride"],
    bornes = noms.map(() => [Infinity, -Infinity]),
    gagnants = new Set();
  let n = 0;
  for (const f of [-1, 0, 1]) {
    const b = { ...base, prix: base.prix * (1 + (f * ecart) / 100) };
    const variantes = options.map((x) => {
      const liste = [];
      for (const signe of [-1, 0, 1])
        for (const d of [0, retard])
          for (const r of [0, risque]) {
            const k = 1 + (signe * ecart) / 100;
            liste.push(
              calculer(b, {
                ...x,
                equipe: k * x.equipe,
                maintien: k * x.maintien,
                reste: k * (x.reste || 0),
                depart: k * x.depart,
                delai: x.delai + d,
                risque: Math.min(100, x.risque + r),
              }),
            );
          }
      return liste;
    });
    for (const a of variantes[0])
      for (const c of variantes[1]) {
        const valeurs = [a.ref, a.cout, c.cout].map(Math.round);
        const min = Math.min(...valeurs);
        valeurs.forEach((v, i) => {
          bornes[i][0] = Math.min(bornes[i][0], v);
          bornes[i][1] = Math.max(bornes[i][1], v);
          if (v === min) gagnants.add(noms[i]);
        });
        n++;
      }
  }
  return { n, bornes, noms, gagnants: [...gagnants] };
}
if (typeof module !== "undefined") module.exports = sensibilite;
if (typeof document !== "undefined") {
  const zone = document.getElementById("incertitude");
  const rubriques = [
    "Contrat actuel",
    "Équipe et maintien",
    "Frais de transition",
    "Prestation résiduelle",
    "Délais et risque",
  ];
  const preuves = rubriques.map((nom) => {
    const ligne = document.createElement("div");
    ligne.className = "justification";
    const lib = document.createElement("span");
    lib.textContent = nom;
    const niveau = document.createElement("select"),
      source = document.createElement("input");
    niveau.setAttribute("aria-label", nom + " — qualité de preuve");
    for (const text of [
      "Hypothèse",
      "Référence indirecte",
      "Observation locale",
    ])
      niveau.add(new Option(text, text));
    source.placeholder = "Pièce et date";
    source.maxLength = 160;
    source.setAttribute("aria-label", nom + " — référence et date");
    ligne.append(lib, niveau, source);
    zone.append(ligne);
    return { nom, niveau, source };
  });
  function actualiser() {
    const sortie = document.getElementById("analyse");
    sortie.replaceChildren();
    if (!document.getElementById("choix").checkValidity()) return;
    const lire = (id) =>
      Object.fromEntries(
        Array.from(document.getElementById(id).elements, (x) => [
          x.name,
          x.valueAsNumber,
        ]),
      );
    const v = lire("plage");
    const res = sensibilite(
      lire("base"),
      [lire("interne"), lire("mixte")],
      v.ecart,
      v.retard,
      v.risque,
      calcul,
    );
    function ajouter(tag, texte) {
      const e = document.createElement(tag);
      e.textContent = texte;
      sortie.append(e);
    }
    ajouter("h2", "Le classement résiste-t-il aux hypothèses ?");
    ajouter(
      "p",
      res.gagnants.length === 1
        ? res.gagnants[0] +
            " reste le moins coûteux dans les combinaisons testées."
        : "Le classement varie ou comporte une égalité. Modes en tête selon les hypothèses — " +
            res.gagnants.join(", ") +
            ".",
    );
    const solides = preuves.filter(
      (x) => x.niveau.selectedIndex === 2 && x.source.value.trim(),
    );
    ajouter(
      "p",
      solides.length +
        " sur 5 groupes avec une observation locale référencée. " +
        (solides.length < 5
          ? "Documentez les hypothèses avant de retenir un budget."
          : "Vérifiez la date et le périmètre des pièces déclarées."),
    );
    const eur = (x) => x.toLocaleString("fr-FR") + " €";
    res.bornes.forEach(([a, b], i) =>
      ajouter("div", res.noms[i] + " · " + eur(a) + " à " + eur(b)),
    );
    ajouter(
      "p",
      "Les 432 combinaisons incluent des doublons si une marge est nulle. Ces fourchettes ne donnent aucune probabilité. Les références sont déclaratives.",
    );
    for (const x of preuves)
      ajouter(
        "div",
        x.nom +
          " — " +
          x.niveau.value +
          " · " +
          (x.source.value.trim() || "sans référence"),
      );
  }
  const f = document.getElementById("choix");
  f.addEventListener("input", actualiser);
  f.addEventListener("change", actualiser);
  f.addEventListener("reset", () => setTimeout(actualiser, 0));
  actualiser();
}
