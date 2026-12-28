"""Compiler les dossiers à partir des observations et des lectures proposées."""
import argparse
import csv
from pathlib import Path

from scripts import filiation

RACINE = Path(__file__).resolve().parents[1]
DONNEES = RACINE / "capacites/decision"
VUE = RACINE / "docs/DECISIONS.md"


def dossiers():
    with (DONNEES / "dossiers.csv").open(encoding="utf-8", newline="") as src:
        lecteur = csv.reader(src, delimiter=";", strict=True)
        colonnes = next(lecteur)
        if colonnes != ("id secteur territoire responsable question observations precedent "
                        "transposition limite options essai entreprise").split():
            raise ValueError("Format des dossiers")
        rows = [dict(zip(colonnes, row, strict=True)) for row in lecteur]
    if [x["id"] for x in rows] != [f"{i:02}" for i in range(6, 26)]:
        raise ValueError("Numérotation des dossiers")
    for x in rows:
        if any(not v.strip() for v in x.values()):
            raise ValueError("Dossier incomplet")
        a, b = x["observations"].split(), x["precedent"].split()
        if (len(set(a)) < 2 or len(set(b)) < 2 or len(set(a+b)) != len(a+b)
                or len({i[:3] for i in a}) != 1 or len({i[:3] for i in b}) != 1
                or a[0][:3] == b[0][:3]):
            raise ValueError("Comparaison mal définie")
    return rows


def vue():
    d = filiation.construire()
    obs, pieces = d["observations"], d["pieces"]
    initial = (RACINE / "docs/PROBLEMES.md").read_text(encoding="utf-8")
    index = [line.replace("](#", "](PROBLEMES.md#") for line in initial.splitlines()
             if line.startswith("| [0")]
    if len(index) != 5:
        raise ValueError("Index initial incomplet")
    lignes = ["# Vingt-cinq décisions publiques", "",
              "[Comparaisons](APPARIEMENTS.md) · [Notes économiques](ARBITRAGES_VERIFIES.md) · [Diagnostic local](DIAGNOSTIC.md) · "
              "[Observatoire](../demande/OBSERVATOIRE.md)", "",
              "Choisir un cas par institution ou territoire. Les dates incluent faits, "
              "publications et jalons. Les épreuves proposées restent à conduire. "
              "Les comparaisons portent sur une opération précise, sans inférence causale.", "",
              "| Cas | Institution ou secteur et territoire | Période | Question | Précédent |",
              "|---|---|---|---|---|", *index]
    detail = []
    for x in dossiers():
        a, b = x["observations"].split(), x["precedent"].split()
        dates = [obs[i]["date"][:4] for i in a]
        n = x["id"]
        lignes.append(f"| [{n}](#cas-{n}) | {x['secteur']} · {x['territoire']} | "
                      f"{min(dates)}–{max(dates)} | {x['question']} | {b[0][:3]} |")
        detail += ["", f'<a id="cas-{n}"></a>', f"## {n} · {x['question']}", "",
                   f"**{x['responsable']}** · {x['options']}"]
        if n == "19":
            detail.extend(["", "[Suite de juillet 2026 · notification rapportée par le Sénat](ARBITRAGES_VERIFIES.md)."])
        for titre, ids in [("Situation", a), ("Précédent " + n, b)]:
            detail.extend(["", f"**{titre} · {ids[0][:3]}**", ""])
            for i in ids:
                o = obs[i]
                liens = " · ".join(f"[{k}]({pieces[k]['url']})" for k in o["pieces"])
                detail.append(f"- {i} · {o['date']} ({o['horloge']}) · {o['fait']} "
                              f"({liens} · {o['localisation']})")
        for nom, champ in [("À transposer", "transposition"), ("Limite", "limite"),
                           ("Épreuve et décision", "essai"), ("Entreprise", "entreprise")]:
            detail.extend(["", f"**{nom}** · {x[champ]}"])
    return "\n".join(lignes + detail) + "\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--verifier", action="store_true")
    args = p.parse_args()
    if args.verifier:
        if VUE.read_text(encoding="utf-8") != vue():
            p.error("Revoir les dossiers et régénérer la vue")
    else:
        print(vue(), end="")
