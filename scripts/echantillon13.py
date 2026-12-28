"""Complément disjoint de 600 notices hors sélection, à clé gelée avant collecte."""

from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
import sys
from scripts.echantillons import lire, journee, BASE
from scripts.collecte12 import collecter

CLE = "d7369dda34907b9ba0a1b4ade037307e228d4cf1"


def tirage():
    exclus = {r["id"] for f in ("sondage.csv", "avis_annuels.csv") for r in lire(f)}
    population = {}
    for n in range(365):
        for r in journee(BASE, date(2025, 10, 1) + timedelta(days=n))[0]:
            if r["id"] not in exclus:
                population[r["id"]] = r
    if len(population) != 123256:
        raise ValueError("Population modifiée")
    return sorted(population, key=lambda k: sha256((CLE + "/" + k).encode()).digest())[
        :600
    ]


if __name__ == "__main__":
    collecter(Path(sys.argv[1]), tirage())
