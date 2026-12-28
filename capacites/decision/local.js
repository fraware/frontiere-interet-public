// Portage de scripts.capacites.qualifier pour le seul formulaire à champs fermés.
function jour(iso) {
  const ms = Date.parse(iso);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(iso) || iso.startsWith("0000") ||
      !Number.isFinite(ms) || new Date(ms).toISOString().slice(0,10) !== iso)
    throw Error("Date absente ou invalide.");
  return ms / 86400000;
}

function examiner(d) {
  const origine = jour(d.debut), fin = jour(d.arret);
  if (fin < origine || !d.protocole || origine + 210 > jour("9999-12-31"))
    throw Error("Vérifier le plan et les dates.");
  const essais = {}, lots = new Set(), pieces = new Set(), etats = {};
  for (const e of Object.keys(modele.etapes)) etats[e] = "non_observe";
  for (const r of d.essais) {
    const e = r.etape, date = jour(r.date);
    if (date < origine || date > fin || lots.has(r.lot) || pieces.has(r.piece) ||
        [r.lot,r.piece,r.pilote].some(x => !/^[A-Z0-9_-]+$/.test(x)))
      throw Error("Contrôler les dates, les codes et l’unicité des lots et des pièces.");
    lots.add(r.lot);
    pieces.add(r.piece);
    essais[e] = r;
    const [a,b] = modele.etapes[e], ecart = date - origine;
    const valeurs = [r.execution,r.qualite,r.delai,r.sans_appui];
    if (ecart < a || ecart > b) etats[e] = "hors_fenetre";
    else if (!r.controle) etats[e] = "non_arbitre";
    else if (!r.temoin) etats[e] = "comparaison_invalide";
    else if (valeurs.includes(false)) etats[e] = "echec";
    else if (valeurs.includes(null)) etats[e] = "incomplet";
    else if (e !== "incident" && !r.usage_reel) etats[e] = "usage_non_etabli";
    else etats[e] = "succes";
  }
  if (essais.releve) {
    if (!essais.routine) etats.releve = "pilote_initial_inconnu";
    else if ([essais.routine.pilote,essais.incident?.pilote].includes(essais.releve.pilote))
      etats.releve = "pilote_non_remplace";
  }
  const valeurs = Object.values(etats);
  const verdict = valeurs.includes("echec") ? "critere_non_satisfait" :
    valeurs.every(v => v === "succes") ? "autonomie_demontree_sur_le_perimetre" : "indetermine";
  return {etats,verdict,essais,origine,fin};
}

function rapportLocal(d) {
  const {etats,verdict,essais,origine,fin} = examiner(d);
  const iso = n => new Date((origine+n)*86400000).toISOString().slice(0,10);
  const lignes = ["# " + modele.taches[d.tache].nom, modele.decisions[verdict],
                  "| Épreuve | Fenêtre | Résultat | Suite |"];
  for (const [e,[a,b]] of Object.entries(modele.etapes)) {
    const etat = etats[e];
    let suite = modele.suites[etat] || (origine+b < fin ? "Ouvrir une nouvelle série." :
      origine+a > fin ? "Programmer le lot réservé." : "Documenter l’essai.");
    if (etat === "echec") suite += " " + ["execution","qualite","delai","sans_appui"]
      .filter(k => essais[e][k] === false).map(k => criteres[k]).join(", ");
    lignes.push(`| ${noms[e]} | ${iso(a)} au ${iso(b)} | ${etat} | ${suite} |`);
  }
  return lignes.join("\n");
}

el("effacer").onclick = () => {
  el("tache").selectedIndex = 0;
  el("tache").onchange();
  el("debut").value = el("arret").value = "";
  el("decision").textContent = "Relevé effacé. Les fichiers déjà exportés restent sur votre appareil.";
};
window.addEventListener("pagehide", () => el("effacer").click());
