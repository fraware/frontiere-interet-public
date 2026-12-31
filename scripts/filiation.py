"""Croiser les pièces du panel, sans confondre proximité documentaire et indépendance."""
import argparse
import csv
from hashlib import sha256
from itertools import combinations
from urllib.parse import urlsplit

from scripts.correspondances import RACINE, REPERES, exporter
from scripts.panel import couverture, disjoints, panel

BASE = RACINE / "capacites/filiation"
VUE = RACINE / "docs/FILIATION.md"


def table(nom, champs):
    with (BASE / nom).open(encoding="utf-8", newline="") as fichier:
        lecteur = csv.DictReader(fichier, delimiter=";")
        if lecteur.fieldnames != champs.split():
            raise ValueError(f"Colonnes inattendues dans {nom}")
        for ligne in lecteur:
            if None in ligne or any(not v or v != v.strip() for v in ligne.values()):
                raise ValueError(f"Ligne incomplète dans {nom}")
            yield ligne


def fermeture(pieces, arcs):
    """Calculer les dépendances transitives certaines, sans inférer de lien inverse."""
    parents = {p: set() for p in pieces}
    for a, b in arcs:
        if a not in parents or b not in parents or b in parents[a]:
            raise ValueError("Reprise inconnue ou dupliquée")
        parents[a].add(b)
    resultat = {}
    actifs = set()

    def visiter(p):
        if p in actifs:
            raise ValueError("Cycle de reprises")
        if p not in resultat:
            actifs.add(p)
            resultat[p] = {p}.union(*(visiter(q) for q in parents[p]))
            actifs.remove(p)
        return resultat[p]

    for p in parents:
        visiter(p)
    return resultat


def analyser(data, lectures, liens):
    sources = data["sources"]
    index = {x["piece"]: x for x in lectures}
    if (len(index) != len(lectures) or index.keys() != sources.keys()
            or any(x["mode"] not in {"index", "document", "git"} for x in lectures)):
        raise ValueError("Relecture absente, dupliquée ou invalide")
    taches, obs, pieces = {}, {}, {}
    for p, s in sorted(sources.items()):
        pieces[p] = {**s, **index[p]}
    for k, t in sorted(data["taches"].items()):
        taches[k] = {champ: v for champ, v in t.items() if champ != "observations"}
        taches[k]["observations"] = []
        for o in t["observations"]:
            i = o["id"]
            refs = [o["source"]] + ([o["complement"]] if o["complement"] else [])
            if (i in obs or i[:3] != k or o.get("tache", k) != k or not set(refs) <= pieces.keys()
                    or len(refs) != len(set(refs)) or not o["repere"] or not o["fait"]):
                raise ValueError(f"Relation invalide {i}")
            obs[i] = {**o, "tache": k, "pieces": refs, "localisation": REPERES.get(i, o["repere"])}
            taches[k]["observations"].append(i)
    vus = set()
    for lien in liens:
        a, b, nature = (lien[x] for x in ("aval", "amont", "relation"))
        espace = pieces if nature in {"reprise", "notice"} else obs
        cle = (nature, (a, b) if nature == "reprise" else tuple(sorted((a, b))))
        if (nature not in {"reprise", "notice", "texte", "divergence", "perimetre"}
                or a not in espace or b not in espace or a == b or cle in vus):
            raise ValueError(f"Lien invalide {cle}")
        vus.add(cle)
    dep = fermeture(pieces, [(l["aval"], l["amont"]) for l in liens if l["relation"] == "reprise"])
    for o in obs.values():
        o["dependances"] = sorted(set().union(*(dep[p] for p in o["pieces"])))
    retrait = {}
    for p in pieces:
        impact = sorted(i for i, o in obs.items() if p in o["dependances"])
        if not impact:
            raise ValueError(f"Pièce orpheline {p}")
        retrait[p] = {"observations": impact, "taches": sorted({obs[i]["tache"] for i in impact})}

    # Les ressemblances d’adresse ne sont que des invitations à vérifier.
    alias = []
    def adresse(p):
        u = urlsplit(pieces[p]["url"])
        return u.netloc.lower().removeprefix("www."), u.path.rstrip("/"), u.query

    for a, b in combinations(pieces, 2):
        if adresse(a) == adresse(b):
            alias.append([a, b])

    paires = []
    for k, t in taches.items():
        for i, j in combinations(t["observations"], 2):
            a, b = obs[i], obs[j]
            if not disjoints(a, b) or a["horloge"] != "fait" or b["horloge"] != "fait":
                continue
            if a["debut"] > b["debut"]:
                i, j, a, b = j, i, b, a
            commun = set(a["dependances"]) & set(b["dependances"])
            producteurs = [set(pieces[p]["producteur"] for p in x["dependances"]) for x in (a, b)]
            partages = producteurs[0] & producteurs[1]
            paires.append(dict(tache=k, avant=i, apres=j, communes=sorted(commun),
                               producteurs_communs=sorted(partages),
                               principaux_distincts=pieces[a["source"]]["producteur"] !=
                               pieces[b["source"]]["producteur"],
                               sans_objet=any(x.get("trace") == "sans_objet" for x in (a, b))))
    niveaux = couverture(data)
    for nom, predicat in (
        ("faits", lambda p: True),
        ("pieces", lambda p: obs[p["avant"]]["source"] != obs[p["apres"]]["source"]),
        ("producteurs", lambda p: p["principaux_distincts"]),
    ):
        if sorted({p["tache"] for p in paires if predicat(p)}) != niveaux[nom]:
            raise ValueError(f"Écart avec le panel pour {nom}")
    niveaux["supports_disjoints"] = sorted({p["tache"] for p in paires if not p["communes"]})
    niveaux["producteurs_disjoints"] = sorted({p["tache"] for p in paires if not p["producteurs_communs"]})
    for p, effet in retrait.items():
        restantes = [r for r in paires if p not in obs[r["avant"]]["dependances"]
                     and p not in obs[r["apres"]]["dependances"]]
        for niveau, selection in (("faits", restantes),
                                  ("producteurs_disjoints", [r for r in restantes if not r["producteurs_communs"]])):
            effet["perte_" + niveau] = sorted(set(niveaux[niveau]) - {r["tache"] for r in selection})
    return dict(version=1, taches=taches, observations=obs, pieces=pieces, liens=liens,
                retrait=retrait, paires=paires, niveaux=niveaux, alias_a_examiner=alias)


def construire():
    return analyser(panel(), list(table("lectures.csv", "piece mode controle")),
                    list(table("liens.csv", "aval amont relation motif")))


def vue(d):
    n = d["niveaux"]
    lignes = ["# Qui documente les cinquante tâches ?", "",
              "[Méthode](AUDIT_P01.md) · [Programme](PROGRAMME_2027.md) · 27 décembre 2026", "",
              "## Deux faits sur des périodes disjointes", "",
              "Chaque condition porte sur une même paire. Les deux dernières lignes examinent "
              "aussi les compléments et les reprises documentées. Aucune ne démontre l’indépendance.", ""]
    for k, nom in [("faits", "Deux faits"), ("pieces", "Pièces principales distinctes"),
                   ("producteurs", "Producteurs principaux distincts"),
                   ("supports_disjoints", "Aucune pièce partagée"),
                   ("producteurs_disjoints", "Aucun libellé de producteur partagé")]:
        lignes.append(f"- {nom} · {len(n[k])} tâches · " + ", ".join(n[k]))
    lignes += ["", "## Paires à producteurs principaux distincts", "",
               "| Paire | Pièces communes | Producteurs communs |",
               "| --- | --- | --- |"]
    for p in d["paires"]:
        if p["principaux_distincts"]:
            lignes.append(f"| {p['avant']} → {p['apres']} | {', '.join(p['communes']) or '—'} "
                          f"| {', '.join(p['producteurs_communs']) or '—'} |")
    lignes += ["", "## Sensibilité au retrait d’une pièce", "",
               "Tâches qui perdraient leur dernière paire admissible si toute observation "
               "citant cette pièce, même en complément ou par reprise, devait être suspendue.", "",
               "| Pièce | Deux faits | Producteurs disjoints |", "| --- | --- | --- |"]
    for p, effet in d["retrait"].items():
        if effet["perte_faits"] or effet["perte_producteurs_disjoints"]:
            lignes.append(f"| {p} | {', '.join(effet['perte_faits']) or '—'} "
                          f"| {', '.join(effet['perte_producteurs_disjoints']) or '—'} |")
    lignes += ["", "## Liens examinés", ""]
    for l in d["liens"]:
        lignes.append(f"- {l['aval']} · {l['amont']} ({l['relation']}) — {l['motif']}")
    lignes += ["", "## Registre des pièces", "",
               "Chaque lien est suivi des observations à réexaminer si la pièce disparaît. "
               "Le mode index signale une lecture sur copie indexée. Les réserves figurent dans la méthode.", ""]
    for p, s in d["pieces"].items():
        lignes.append(f"- [{p} · {s['producteur']}]({s['url']}) ({s['mode']}) — {s['controle']} "
                      + " · " + ", ".join(d["retrait"][p]["observations"]))
    lignes += ["", "## Observations par tâche", "",
               "Ordre des pièces dans chaque ligne — principale puis complément. "
               "La date reste celle du corpus historique, avec sa précision initiale.", ""]
    for k, t in d["taches"].items():
        lignes += [f"### {k} · {t['unite']} · {t['nom']}", "", t["limite"], ""]
        for i in t["observations"]:
            o = d["observations"][i]
            lignes.append(f"- **{i}** · {o['date']} ({o['horloge']}) · {' + '.join(o['pieces'])} "
                          f"· {o['fait']} — {o['localisation']}")
        lignes.append("")
    lignes_publiques = [
        ligne.replace("SI-Paye", "système d’information de paie").replace(
            "SI Paye", "système d’information de paie"
        )
        for ligne in lignes
    ]
    return "\n".join(lignes_publiques + ["Empreinte SHA-256 du JSON · `" + sha256(exporter(d).encode()).hexdigest() + "`", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    groupe = parser.add_mutually_exclusive_group()
    groupe.add_argument("--markdown", action="store_true")
    groupe.add_argument("--verifier", action="store_true")
    args = parser.parse_args()
    data = construire()
    if args.verifier:
        if vue(data) != VUE.read_text(encoding="utf-8"):
            parser.error("Dérive du registre, revoir les sources avant publication")
    else:
        print(vue(data) if args.markdown else exporter(data), end="")
