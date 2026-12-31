"""Reconstituer les chronologies après retrait et préparer deux lectures séparées."""
import argparse
import csv
import hashlib
import io
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit

from scripts import filiation
from scripts.correspondances import RACINE, exporter
from scripts.panel import periode

BASE = RACINE / "capacites/contre_enquete"
VUE = RACINE / "docs/CONTRE_ENQUETE.md"
RETRAIT = {"P01", "P44", "P51", "P58"}
PORTEE = ["meme", "partiel", "autre"]
ETIQUETTES = dict(zip(PORTEE, ["Même événement", "Portée réduite", "Autre chronologie"]))
COLONNES = ["edition", "lecteur", "code", "url", "acces", "periode", "nature",
            "constat", "repere", "informateur", "reserve"]


def lire(nom, champs):
    with (BASE / (nom + ".csv")).open(encoding="utf-8", newline="") as src:
        lignes = list(csv.reader(src, delimiter=";", strict=True))
    if not lignes or lignes[0] != champs.split():
        raise ValueError(f"Colonnes de {nom}")
    resultat = {}
    for ligne in lignes[1:]:
        item = dict(zip(lignes[0], ligne, strict=True))
        if ligne[0] in resultat or any(not v.strip() or v != v.strip() for v in ligne):
            raise ValueError(f"Doublon ou valeur vide dans {nom}")
        resultat[ligne[0]] = item
    return resultat


def pertes(d, retrait):
    """Retrait simultané, même en cas de complément ou de reprise indirecte."""
    restants = {i for i, o in d["observations"].items() if retrait.isdisjoint(o["dependances"])}
    conserves = {p["tache"] for p in d["paires"] if {p["avant"], p["apres"]} <= restants}
    return sorted(set(d["niveaux"]["faits"]) - conserves)


def construire():
    d = filiation.construire()
    pieces = lire("pieces", "id producteur titre url")
    origines = lire("origines", "observation origine limite piece_a_obtenir")
    lignes = lire("chronologies", "id date piece initial portee repere constat")
    if set(pieces) & set(d["pieces"]):
        raise ValueError("Identifiant déjà attribué")
    adresses = set()
    for k, s in (d["pieces"] | pieces).items():
        u = urlsplit(s["url"])
        cle = (u.netloc.lower().removeprefix("www."), u.path.rstrip("/"), u.query)
        if u.scheme != "https" or not u.hostname or u.username or cle in adresses:
            raise ValueError(f"URL incorrecte ou doublon {k}")
        adresses.add(cle)
    paires = [[p["avant"], p["apres"]] for p in d["paires"] if not p["producteurs_communs"]]
    if set(origines) != {i for paire in paires for i in paire}:
        raise ValueError("Audit des origines incomplet")
    perdues = pertes(d, RETRAIT)
    if set(lignes) != {k + suffixe for k in perdues for suffixe in ("-A", "-B")}:
        raise ValueError("Chaque tâche perdue doit avoir deux entrées")
    interdites = set(RETRAIT)
    arcs = [(x["aval"], x["amont"]) for x in d["liens"] if x["relation"] == "reprise"]
    for p, parents in filiation.fermeture(d["pieces"], arcs).items():
        if parents & RETRAIT:
            interdites.add(p)
    for i, x in lignes.items():
        p, ref = x["piece"], x["initial"]
        if p in interdites or p not in pieces.keys() | d["pieces"].keys():
            raise ValueError(f"Appui exclu ou absent {i}")
        if x["portee"] not in PORTEE or (ref == "-") != (x["portee"] == "autre"):
            raise ValueError(f"Portée incompatible {i}")
        if ref != "-":
            o = d["observations"].get(ref)
            if not o or o["tache"] != i[:3] or o["date"] != x["date"] or o["horloge"] != "fait":
                raise ValueError(f"Alignement impossible {i}")
    groupes = {p: [] for p in PORTEE}
    for t in perdues:
        a, b = lignes[t + "-A"], lignes[t + "-B"]
        if periode(a["date"])[1] >= periode(b["date"])[0]:
            raise ValueError(f"Périodes non disjointes {t}")
        groupes[max((a["portee"], b["portee"]), key=PORTEE.index)].append(t)
    return dict(retrait=sorted(RETRAIT), pertes=perdues, groupes=groupes, lignes=lignes,
                paires=paires, origines=origines, pieces=pieces)


def vue(d):
    out = ["# Après le retrait de quatre pièces", "",
           "[Méthode et réserves](BILAN_P014.md) · [Dossiers de décision](PROBLEMES.md)", "",
           "Chaque ligne est une lecture de remplacement. Le corpus initial reste inchangé. "
           "Le classement de chaque tâche retient la correspondance la plus faible de ses deux lignes.", ""]
    for g, taches in d["groupes"].items():
        out.extend([f"## {ETIQUETTES[g]} · {len(taches)} tâches", ""])
        for t in taches:
            out.extend([f"### {t}", ""])
            for suffixe in ("-A", "-B"):
                x = d["lignes"][t + suffixe]
                ref = x["initial"] if x["initial"] != "-" else "nouveau repère"
                out.append(f"- **{x['date']}** · {x['piece']} · {x['repere']} · {ref} "
                           f"({ETIQUETTES[x['portee']].lower()}) — {x['constat']}")
            out.append("")
    out += ["## Origine des informations", "",
            "Paires du [registre initial](FILIATION.md) sans producteur commun cité. "
            "Pour chaque ligne, la dernière phrase indique la pièce à rechercher.", ""]
    for t in sorted({i[:3] for i in d["origines"]}):
        out.extend([f"### {t} · Origines", "",
                    " · ".join(f"{a} → {b}" for a, b in d["paires"] if a.startswith(t)), ""])
        for i, x in d["origines"].items():
            if i.startswith(t):
                out.extend([f"**{i}** · {x['origine']}. {x['limite']} À obtenir — {x['piece_a_obtenir']}.", ""])
    out.extend(["## Sources supplémentaires", "",
                "R21, R22, R23 et R24 servent à la contradiction ou au contexte. "
                "Les codes P renvoient au [registre des pièces initiales](FILIATION.md).", ""])
    for k, x in d["pieces"].items():
        out.append(f"- [{k} · {x['producteur']} · {x['titre']}]({x['url']})")
    lignes_publiques = [
        ligne.replace("SI-Paye", "système d’information de paie").replace(
            "SI Paye", "système d’information de paie"
        )
        for ligne in out
    ]
    return "\n".join(lignes_publiques) + "\n"


def lot(lecteur):
    """Corpus de lecture sans conclusions. Deux ordres déterministes distincts."""
    if lecteur not in ("A", "B"):
        raise ValueError("Lecteur inconnu")
    d = construire()
    pieces = filiation.construire()["pieces"] | d["pieces"]
    empreinte = hashlib.sha256(exporter({k: p["url"] for k, p in pieces.items()}).encode()).hexdigest()
    def code(k):
        return hashlib.sha256((empreinte + lecteur + k).encode()).hexdigest()[:16]
    return {code(k): (k, [empreinte, lecteur, code(k), pieces[k]["url"]])
            for k in sorted(pieces, key=code)}


def formulaire(lecteur):
    flux = io.StringIO(newline="")
    sortie = csv.writer(flux, delimiter=";", lineterminator="\n")
    sortie.writerow(COLONNES)
    for _, entete in lot(lecteur).values():
        sortie.writerow(entete + [""] * (len(COLONNES) - len(entete)))
    return flux.getvalue()


def charger(chemin, lecteur):
    """Une pièce peut porter plusieurs constats. Aucun dossier silencieusement omis."""
    attendus = lot(lecteur)
    r = defaultdict(list)
    with chemin.open(encoding="utf-8-sig", newline="") as src:
        table = csv.reader(src, delimiter=";", strict=True)
        if next(table, []) != COLONNES:
            raise ValueError("En-tête modifié")
        for numero, ligne in enumerate(table, 2):
            x = dict(zip(COLONNES, ligne, strict=True))
            if x["code"] not in attendus or attendus[x["code"]][1] != ligne[:4]:
                raise ValueError(f"Lot ou adresse modifiée ligne {numero}")
            k = attendus[x["code"]][0]
            if x["acces"] == "lu":
                if x["nature"] not in {"fait", "jalon", "document", "indetermine"} or any(
                        not x[c].strip() for c in ("constat", "repere", "informateur")):
                    raise ValueError(f"Constat incomplet {k}")
                if x["periode"] != "inconnue":
                    periode(x["periode"])
            elif x["acces"] != "inaccessible" or not x["reserve"].strip() or any(ligne[5:10]):
                raise ValueError(f"Lecture non renseignée ou contradictoire {k}")
            if ligne[4:] in r[k] or (r[k] and (x["acces"] == "inaccessible" or r[k][0][0] != x["acces"])):
                raise ValueError(f"Doublon ou accès contradictoire {k}")
            r[k].append(ligne[4:])
    if len(r) != len(attendus):
        raise ValueError("Pièces manquantes")
    return r


def rapprocher(a, b):
    """Égalité textuelle uniquement. Toute appréciation sémantique reste humaine."""
    x, y = charger(a, "A"), charger(b, "B")
    return {k: {"A": x[k], "B": y[k], "identique": sorted(x[k]) == sorted(y[k]),
                "deux_lectures": x[k][0][0] == y[k][0][0] == "lu"}
            for k in sorted(x)}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    choix = p.add_mutually_exclusive_group()
    choix.add_argument("--markdown", action="store_true")
    choix.add_argument("--verifier", action="store_true")
    choix.add_argument("--lot", choices=("A", "B"))
    choix.add_argument("--rapprocher", type=Path, nargs=2)
    args = p.parse_args()
    if args.verifier:
        if vue(construire()) != VUE.read_text(encoding="utf-8"):
            p.error("La vue a changé, contrôler les rapprochements")
    elif args.lot:
        print(formulaire(args.lot), end="")
    elif args.rapprocher:
        print(exporter(rapprocher(*args.rapprocher)), end="")
    else:
        d = construire()
        print(vue(d) if args.markdown else exporter(d), end="")
