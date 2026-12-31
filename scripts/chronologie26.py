"""Diagnostic rétrospectif séparé du gel, avec embargo et exclusion d'acheteur."""

from datetime import date, timedelta
from scripts.registre26 import taux, acheteur, lire, ecrire
from pathlib import Path
import json, sys


def controler(t, cles):
    for x in t:
        debut = date.fromisoformat(x["centre"]) - timedelta(days=90)
        if date.fromisoformat(x["publication"]) >= debut:
            continue
        avant = [
            y
            for y in t
            if date.fromisoformat(y["centre"]) + timedelta(days=120) < debut
            and cles[x["avis"]] != cles[y["avis"]]
        ]
        groupe = [y for y in avant if y["groupe"] == x["groupe"]]
        if not groupe:
            continue
        p = taux(avant, x["groupe"])
        ref = taux(avant, "ensemble")
        y = int(x["observe"])
        yield dict(
            avis=x["avis"],
            ouverture=debut,
            apprentissage=len(avant),
            groupe=len(groupe),
            probabilite=p,
            reference=ref,
            observe=y,
            brier=(p - y) ** 2,
            brier_reference=(ref - y) ** 2,
        )


if __name__ == "__main__":
    t = lire("base26.csv")
    ids = {x["avis"] for x in t}
    cles = {
        r["id"]: acheteur(r["acheteur"])
        for r in map(json.loads, (Path(sys.argv[1]) / "reseaux").open())
        if r["id"] in ids
    }
    ecrire("chronologie26.csv", list(controler(t, cles)))
