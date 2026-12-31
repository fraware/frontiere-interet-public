"""Vue documentaire P0.1. Lecture locale uniquement, aucune migration de la base."""
import argparse
import gzip
import json
from datetime import date
from hashlib import sha256
from pathlib import Path

from scripts.capacites import corpus
from scripts.panel import periode

RACINE = Path(__file__).resolve().parents[1]
JOUR = "2026-08-03"
AVIS = "26-77392"
ARCHIVE = Path("institutionnel/besoins_publics/historique_boamp/2026/08")
VUE = Path("docs/CORRESPONDANCES.md")
# Le second document du Sénat rapporte le même témoignage.
REPRISES = {"P20": "P19"}
# Pagination imprimée et page du fichier, toutes deux à partir de 1.
REPERES = {
    "FAC01": "P01 p. 22/69, note 14, PDF 22",
    "FAC03": "P02 p. 43, calendrier UNIDIS · P01 p. 22/69, § 3.1.1.2",
    "FAC04": "P02 p. 43, calendrier UNIDIS · P01 p. 22/69, § 3.1.1.2",
    "FAC05": "P03 § 2.2, p. 18, PDF 19",
    "TEL01": "P04 § 4.1.2, p. 25/65, PDF 27 · P01 § 3.1.2, p. 23/69",
    "TEL02": "P01 § 3.1.2, p. 23/69, PDF 23",
    "TEL03": "P04 § 4.1.2, p. 25/65, PDF 27",
    "FCR03": "P20 encadré sur France compétences, langage R et attribution à l’audition",
}
QUESTIONS = {
    "FAC": "Une recrue sait-elle régulariser une facture à partir d’un index validé ?",
    "TEL": "Les flux restent-ils exploitables après une interruption et une reprise ?",
    "FCR": "Une seconde équipe sait-elle simuler un nouveau plan de comptes ?",
    AVIS: "Existe-t-il une demande récurrente pour cette méthode d’évaluation ?",
}


def avis(racine):
    """Contrôler la journée entière avant de sélectionner l’avis initial."""
    chemin = racine / ARCHIVE / JOUR
    meta = json.loads(chemin.with_suffix(".json").read_text(encoding="utf-8"))
    brut = chemin.with_suffix(".jsonl.gz").read_bytes()
    if (meta["jour_parution"] != JOUR or meta["octets_archive"] != len(brut)
            or sha256(brut).hexdigest() != meta["sha256_archive_gzip"]):
        raise ValueError("Archive BOAMP incohérente")
    donnees = gzip.decompress(brut)
    if sha256(donnees).hexdigest() != meta["sha256_octets_decompresses"]:
        raise ValueError("Contenu BOAMP incohérent")
    lignes = [json.loads(ligne) for ligne in donnees.splitlines()]
    index = {x["id"]: x for x in lignes}
    if (not len(index) == len(lignes) == meta["avis_distincts"] == meta["avis_recus"]
            or any(x["date_parution"] != JOUR for x in lignes) or AVIS not in index):
        raise ValueError("Journée BOAMP incomplète, mal datée ou dupliquée")
    a = index[AVIS]
    if (a["etat_avis"] != "INITIAL" or a["acheteur"] != "SGDSN"
            or a["contenu_integral_copie"] is not False or "SEPIA" not in a["objet"]
            or a["avis"] != f"https://www.boamp.fr/pages/avis/?q=idweb:{AVIS}"):
        raise ValueError("Avis hors du périmètre examiné")
    return a, meta


def delai(debut, fin):
    """Bornes en jours écoulés pour deux périodes disjointes."""
    a, b = map(date.fromisoformat, periode(debut))
    c, d = map(date.fromisoformat, periode(fin))
    if b >= c:
        raise ValueError("Ordre temporel indéterminé")
    return [(c - b).days, (d - a).days]


def construire(racine=RACINE):
    """Conserver les identifiants et distinguer l’avis d’une tâche éprouvée."""
    data = corpus(racine / "capacites")
    dossiers = {}
    relations = {}
    pieces = {}
    for cle, question in QUESTIONS.items():
        dossiers[cle] = {"question": question, "resultat": None}
        if cle != AVIS:
            dossiers[cle]["tache"] = data["taches"][cle]
    for o in data["observations"]:
        if o["tache"] not in dossiers:
            continue
        refs = [o["source"]] + ([o["complement"]] if o["complement"] else [])
        pieces.update({p: data["sources"][p] for p in refs})
        relations[o["id"]] = {
            "dossier": o["tache"], "date": o["date"], "horloge": o["horloge"],
            "date_collecte": None, "statut": "témoignage repris" if o["source"] in REPRISES
            else "déclaration" if o["source"] == "P19" else "lecture documentaire",
            "nature": o["trace"], "constat": o["fait"], "repere_initial": o["repere"],
            "repere": REPERES.get(o["id"], o["repere"]),
            "pieces": refs, "origines": sorted({REPRISES.get(p, p) for p in refs}),
        }
    a, meta = avis(racine)
    dossiers[AVIS]["avis"] = a
    pieces[AVIS] = {"producteur": "DILA", "url": a["avis"], "titre": "Notice normalisée",
                    "collecte": meta["collecte_le"], "archive": meta["sha256_archive_gzip"]}
    relations[AVIS] = {
        "dossier": AVIS, "date": a["date_parution"], "horloge": "parution",
        "date_collecte": meta["collecte_le"], "statut": "notice normalisée",
        "nature": "avis initial", "constat": a["objet"], "repere": "Champ objet",
        "pieces": [AVIS], "origines": [AVIS],
    }
    # Un retrait signale une relecture nécessaire, jamais une réfutation automatique.
    impact = {p: sorted(k for k, r in relations.items()
                        if p in r["pieces"] or p in r["origines"]) for p in pieces}
    calculs = {}
    for cible, depart, arrivee in (("rive gauche", "FAC01", "FAC03"),
                                    ("rive droite", "FAC01", "FAC04"),
                                    ("difficulté déclarée", "FCR01", "FCR02")):
        calculs[cible] = {"observations": [depart, arrivee],
                          "jours": delai(relations[depart]["date"], relations[arrivee]["date"])}
    return {"version": 1, "dossiers": dossiers, "relations": relations, "pieces": pieces,
            "retrait": impact, "calculs": calculs, "reprises": REPRISES}


def exporter(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def vue(data):
    """Le condensat couvre aussi les champs JSON absents de la vue courte."""
    lignes = ["# Quatre dossiers pour préparer une décision", "",
              "[Méthode et contrôle des sources](CONTROLE_P01.md) · Édition du 27 décembre 2026",
              "", "Les questions restent ouvertes. Les épreuves proposées restent à conduire."]
    for cle, dossier in data["dossiers"].items():
        unite = dossier["tache"]["unite"] if "tache" in dossier else dossier["avis"]["acheteur"]
        lignes.extend(["", f"## {cle} · {unite}", "", dossier["question"], ""])
        for k, r in data["relations"].items():
            if r["dossier"] != cle:
                continue
            refs = " + ".join(r["pieces"])
            lignes.append(f"- **{k}** · {r['date']} ({r['horloge']}) · {refs} · {r['constat']} "
                          f"({r['repere']})")
        if "tache" in dossier:
            t = dossier["tache"]
            lignes.extend(["", t["limite"], "", "**Épreuve proposée**", "", t["epreuve"],
                           "", "**Critère**", "", t["critere"]])
        else:
            lignes.extend(["", "Libellé normalisé. L’avis seul ne prouve ni attribution ni récurrence."])
    lignes.extend(["", "## Intervalles en jours écoulés", "",
                   "Pour France compétences, le calcul suppose la persistance rapportée jusqu’à l’audition. "
                   "À Paris, il mesure le temps depuis la reprise de la distribution.", ""])
    for nom, c in data["calculs"].items():
        a, b = c["jours"]
        valeur = str(a) if a == b else f"{a} à {b}"
        lignes.append(f"- {nom.capitalize()} · {' → '.join(c['observations'])} · {valeur} jours")
    lignes.extend(["", "## Pièces et observations à revoir en cas de retrait", "",
                   "Première pièce principale, puis complément éventuel. P20 reprend P19. "
                   "Les documents distincts ne garantissent pas des témoignages indépendants.", ""])
    for k, p in sorted(data["pieces"].items()):
        lignes.append(f"- [{k} · {p['titre']}]({p['url']}) — " + ", ".join(data["retrait"][k]))
    empreinte = sha256(exporter(data).encode()).hexdigest()
    return "\n".join(lignes + ["", f"Empreinte SHA-256 de l’export JSON UTF-8 (LF) · `{empreinte}`", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choix = parser.add_mutually_exclusive_group()
    choix.add_argument("--markdown", action="store_true")
    choix.add_argument("--verifier", action="store_true")
    args = parser.parse_args()
    data = construire()
    if args.verifier:
        if (RACINE / VUE).read_text(encoding="utf-8") != vue(data):
            parser.error("Données ou vue modifiées. Réexaminer les pièces avant mise à jour.")
    else:
        print(vue(data) if args.markdown else exporter(data), end="")


if __name__ == "__main__":
    main()
