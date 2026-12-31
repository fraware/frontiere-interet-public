"""Chercher des résultats candidats dans les archives quotidiennes avant lecture des avis complets."""

from scripts.suivi_sepia import journee, BASE, normaliser
from scripts.echantillons import lire, ecrire
from scripts.collecte12 import collecter
from datetime import date, timedelta
from collections import defaultdict
from pathlib import Path
import sys, re


def chercher():
    cibles = defaultdict(list)
    objets = defaultdict(list)
    for r in lire("perimetres21.csv"):
        for k, d in [("origine", "publication"), ("retour", "date_retour")]:
            v = (r[k], date.fromisoformat(r[d]), r["objet"], r["acheteur"])
            cibles[r["acheteur"]].append(v)
            objets[r["objet"]].append(v)
    jour = date(2019, 10, 1)
    while jour <= date(2026, 9, 30):
        rows, h = journee(BASE, jour)
        for x in rows:
            if x["date_limite_reponse"] or not x["objet"]:
                continue
            b = normaliser(x["acheteur"] or "")
            direct = cibles.get(b, [])
            if not direct and not re.search(
                "assainissement|[eé]clairage|eau potable|humide", x["objet"], re.I
            ):
                continue
            o = normaliser(x["objet"])
            for avis, d, t, b0 in set(direct + objets.get(o, [])):
                j = (jour - d).days
                if not 7 <= j <= 550:
                    continue
                a = set(t.split())
                z = set(o.split())
                sim = len(a & z) / len(a | z)
                if sim >= 0.35:
                    yield dict(
                        consultation=avis,
                        candidat=x["id"],
                        jours=j,
                        objet_identique=int(t == o),
                        acheteur_identique=int(b == b0),
                        similarite=round(sim, 4),
                        archive=h,
                    )
        jour += timedelta(days=1)


if __name__ == "__main__":
    t = sorted(chercher(), key=lambda x: (x["consultation"], x["candidat"]))
    print(len(t), flush=True)
    ecrire("pistes22.csv", t)
    collecter(Path(sys.argv[1]), sorted({x["candidat"] for x in t}))
