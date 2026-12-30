"""Faire varier le préavis sans sélectionner de durée sur les résultats observés."""

from scripts.echantillons import lire, ecrire
from datetime import date, timedelta


def grille():
    t = lire("previsions25.csv")
    for a in range(0, 181, 15):
        for h in (30, 90):
            tests = [(date.fromisoformat(x["fin"]) - timedelta(days=a), x) for x in t]
            eligibles = [
                (d, x)
                for d, x in tests
                if (d - date.fromisoformat(x["origine"])).days >= 270
            ]
            cas = [
                x["avis"]
                for d, x in eligibles
                if x["observe"]
                and abs((date.fromisoformat(x["observe"]) - d).days) <= h
            ]
            yield dict(
                avance=a,
                tolerance=h,
                alertes=len(eligibles),
                succes=len(cas),
                avis=" ".join(cas),
            )


if __name__ == "__main__":
    ecrire("avance25.csv", list(grille()))
