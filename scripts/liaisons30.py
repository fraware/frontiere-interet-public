"""Relecture par identifiant, distincte de la recherche textuelle initiale."""

import hashlib, json, sys
from pathlib import Path
from scripts.collecte12 import collecter
from scripts.echantillons import lire, ecrire

# Dates de fin ou durées initiales et clauses relevées dans les avis.
REGLES = [
    ("18-177774", "", "", "2019", "1 an", "renouvelable 1 fois"),
    ("20-146861", "", "", "2021", "1 an", "renouvelable 1 fois"),
    ("22-143259", "", "", "2023", "2 fois 1 an", "deux fois pour un an"),
    ("25-141387", "", "2026F00033", "12 mois", "non établie", '"dureeMois": "12"'),
    (
        "19-168715",
        "20-12983",
        "20202030000",
        "12 mois",
        "mention sans preuve",
        "45 000,00",
    ),
    (
        "22-129297",
        "22-167944",
        "20232300100",
        "12 mois",
        "mention sans preuve",
        "35 000",
    ),
]


def relire(rep):
    t = lire("avis30.csv")
    collecter(rep, [x["avis"] for x in t])
    avis = {}
    for x in t:
        b = (rep / (x["avis"] + ".json")).read_bytes()
        if hashlib.sha256(b).hexdigest() != x["sha256"]:
            raise ValueError(x["avis"])
        avis[x["avis"]] = json.loads(b)["donnees"].replace("\xa0", " ")
    for a, b, k, periode, clause, motif in REGLES:
        if motif not in avis[a]:
            raise ValueError(a)
        docs = [x for x in lire("marches29.csv") if x["marche"] == k]
        if k and (
            not docs
            or len({(x["date"], x["mois"], x["titulaire"], x["montant"]) for x in docs})
            != 1
        ):
            raise ValueError(k)
        x = docs[0] if docs else {}
        if b:
            an, m, j = x["date"].split("-")
            if x["date"] not in avis[b] and f"{j}/{m}/{an[-2:]}" not in avis[b]:
                raise ValueError(b)
        yield dict(
            consultation=a,
            fin_ou_duree_initiale=periode,
            option=clause,
            attribution=b,
            montant_avis=next(
                (r["montant_attribution"] for r in t if r["avis"] == b), ""
            ),
            decp=k,
            date=x.get("date", ""),
            mois=x.get("mois", ""),
            montant_decp=x.get("montant", ""),
            siret=x.get("titulaire", ""),
            rapprochement=(
                "date acheteur objet et titulaire"
                if b
                else "acheteur objet et calendrier" if k else "non résolu"
            ),
            reconduction_effective="inconnue",
        )


if __name__ == "__main__":
    ecrire("liaisons30.csv", list(relire(Path(sys.argv[1]))))
