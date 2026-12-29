"""Recalcul des agrégats publiés. Aucun montant transféré entre périmètres."""

from pathlib import Path
import csv, sys, hashlib, subprocess
from decimal import Decimal as D
from scripts.echantillons import lire, ecrire
from scripts.identites18 import cle
import openpyxl

sources = {
    "def.xlsx": "https://static.data.gouv.fr/resources/les-paiements-directs-du-ministere-des-armees-a-ses-entreprises-fournisseurs-en-2025/62ec71ae-1546-44c6-84b1-bfd94f98d8f0/20261222-144723/psd-2026-paiements-directs-fournisseurs-2025-.xlsx",
    "issy.csv": "https://data.issy.com/api/explore/v2.1/catalog/datasets/cout-repas-ville-et-famille-2017-et-2018/exports/csv?use_labels=true",
}


def produire(p):
    p.mkdir(parents=True, exist_ok=True)

    def fichier(k):
        f = p / k
        if not f.exists():
            subprocess.run(["curl", "-fsSL", sources[k], "-o", str(f)], check=True)
        return f, hashlib.sha256(f.read_bytes()).hexdigest()

    f, h = fichier("def.xlsx")
    sh = openpyxl.load_workbook(f, read_only=True, data_only=True)["Fig.1"]
    rows = []
    for col, y in [("B", 2024), ("C", 2025)]:

        def montant(n):
            return round(D(str(sh[col + str(n)].value)) * 10**9, 2)

        if str(y) not in str(sh[col + "3"].value) or abs(
            montant(4) - sum(montant(j) for j in (5, 11, 12, 13))
        ) > D(".02"):
            raise ValueError(y)
        for n in (4, 5, 11, 12, 13):
            rows.append(
                dict(
                    annee=y,
                    ligne=n,
                    champ=sh["A" + str(n)].value.strip(),
                    euros=montant(n),
                    source=sources["def.xlsx"],
                    sha256=h,
                )
            )
    ecrire("depenses19.csv", rows)
    f, h = fichier("issy.csv")
    with f.open(encoding="utf-8-sig") as file:
        headers, ville, total, familles, *_ = csv.reader(file, delimiter=";")
    rows = []
    for y, i, j in [(2017, 3, 8), (2018, 1, 7), (2019, 5, 9)]:
        if any(str(y) not in headers[a] for a in (i, i + 1, j)):
            raise ValueError(y)
        ecart = D(total[i]) - D(ville[i]) - D(familles[i])
        rows.append(
            dict(
                annee=y,
                repas=int(D(total[j])),
                euros=total[i],
                ville=ville[i],
                familles=familles[i],
                ecart=ecart,
                unitaire_publie=total[i + 1],
                unitaire_calcule=round(D(total[i]) / D(total[j]), 5),
                source=sources["issy.csv"],
                sha256=h,
            )
        )
    ecrire("repas19.csv", rows)
    contrats = lire("attributions15.csv")
    lies = []
    for r in lire("paiements18.csv"):
        if r["agregat"] == "1":
            continue
        for x in lire("identites17.csv"):
            if cle(x["nom"]) != cle(r["libelle"]):
                continue
            (a,) = [
                z
                for z in contrats
                if all(x[k] == z[k] for k in ("avis", "lot", "contrat", "offre"))
            ]
            lies.append(
                dict(
                    libelle_2021=r["libelle"],
                    nom=x["nom"],
                    siren_avis=x["siren"],
                    avis=x["avis"],
                    lot=x["lot"],
                    reference=a["reference"],
                    conclusion=a["conclusion"],
                    source=x["source"],
                    imputation="exclue, exercice différent",
                )
            )
    ecrire("rapprochements19.csv", lies)


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
