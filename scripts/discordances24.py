"""Comparer les dates sur les mêmes séries et conserver chaque changement de verdict."""

from scripts.echantillons import lire, ecrire
from scripts.durees21 import cible
from datetime import date


def produire():
    for r in lire("contrats24.csv"):
        if not r["prolongee"]:
            continue
        d = date.fromisoformat(r["publication"])
        observe = date.fromisoformat(r["observe"]) if r["observe"] else None

        def juste(v):
            return int(
                observe is not None
                and abs((date.fromisoformat(str(v)) - observe).days) <= 90
            )

        yield dict(
            avis=r["avis"],
            publication=r["publication"],
            retour=r["retour"],
            observe=r["observe"],
            base=juste(r["cible_initiale"]),
            options=juste(r["cible_prolongee"]),
            fixe=juste(cible(d, 36)),
        )


if __name__ == "__main__":
    ecrire("discordances24.csv", list(produire()))
