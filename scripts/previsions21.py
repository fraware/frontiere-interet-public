"""Tester quatre calendriers fixes sur des retours documentaires, sans choisir le meilleur par paire."""

from scripts.echantillons import lire, ecrire
from scripts.registre15 import charger

from pathlib import Path
import sys, re, statistics
from datetime import date


def produire(p):
    t = lire("retours_bruts21.csv")
    a = charger(p, [r[k] for r in t for k in ("origine", "retour")])
    v = []
    reseaux = []
    for r in t:
        x = a[r["origine"]]
        y = a[r["retour"]]
        if (
            x["dateparution"] != r["publication"]
            or y["dateparution"] != r["date_retour"]
            or x["empreinte"] == y["empreinte"]
        ):
            raise ValueError(r)
        objet = r["objet"]
        if re.search("assainissement|eau potable|reseaux humides", objet):
            f = "eau et assainissement"
        elif re.search("eclairage public", objet):
            f = "éclairage"
        else:
            f = "autres"
        if x["nature"] != "APPEL_OFFRE" or y["nature"] != "APPEL_OFFRE":
            raise ValueError(r["origine"])

        def departement(avis):
            return " ".join(sorted(avis["code_departement"] or []))

        def categorie(avis):
            return " ".join(sorted(avis["type_marche"] or []))

        def ref(avis):
            refs = set(
                re.findall(r'"REFERENCE_MARCHE"\s*:\s*"([^"]+)"', avis["donnees"])
            )
            return next(iter(refs)) if len(refs) == 1 else ""

        u = dict(
            **r,
            departement_initial=departement(x),
            departement_retour=departement(y),
            categorie_initiale=categorie(x),
            categorie_retour=categorie(y),
            ref_initiale=ref(x),
            ref_retour=ref(y),
            fonction=f,
            initial_sha=x["empreinte"],
            retour_sha=y["empreinte"],
        )
        v.append(u)
        if f != "autres":
            reseaux.append(u)
    ecrire("reseaux21.csv", reseaux)
    ecrire("retours21.csv", v[:50])
    strict = [
        r
        for r in reseaux
        if r["departement_initial"]
        and r["departement_initial"] == r["departement_retour"]
        and r["categorie_initiale"]
        and r["categorie_initiale"] == r["categorie_retour"]
    ]
    ecrire("perimetres21.csv", strict)
    scores = []
    for label, rows in [
        ("50 premiers", v[:50]),
        ("tous", v),
        ("périmètre constant", strict),
    ]:
        for an in (1, 2, 3, 4):
            erreurs = []
            for r in rows:
                d = date.fromisoformat(r["publication"])
                pred = d.replace(
                    year=d.year + an, day=28 if (d.month, d.day) == (2, 29) else d.day
                )
                erreurs.append((date.fromisoformat(r["date_retour"]) - pred).days)
            scores.append(
                dict(
                    panel=label,
                    n=len(rows),
                    annees=an,
                    erreur_absolue_mediane=statistics.median(map(abs, erreurs)),
                    erreur_absolue_moyenne=round(statistics.mean(map(abs, erreurs)), 2),
                    dans_90j=sum(abs(x) <= 90 for x in erreurs),
                    dans_180j=sum(abs(x) <= 180 for x in erreurs),
                )
            )
    ecrire("scores21.csv", scores)


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
