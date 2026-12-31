"""Relecture exhaustive du sous-corpus 2022 et des pièces des neuf paires."""

from scripts.collecte12 import collecter, lire
import json, sys
from pathlib import Path


def obtenir(p):
    ids = {
        x[k]
        for x in lire("appariements22.csv")
        for k in ("origine", "retour", "resultat_initial", "resultat_retour")
    }
    collecter(p / "bo", sorted(ids))
    ids = {
        x["id"]
        for x in map(json.loads, (p / "reseaux").open())
        if x["date_parution"].startswith("2022")
    }
    if len(ids) != 8597:
        raise ValueError(len(ids))
    collecter(p / "bo", sorted(ids))


if __name__ == "__main__":
    obtenir(Path(sys.argv[1]))
