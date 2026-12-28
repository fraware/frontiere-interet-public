"""Réanalyse économique des fonctions 2025 en imposant quatre égalités supplémentaires."""

from scripts.paires11 import choisir, FONCTIONS
from scripts.echantillons import ecrire
from pathlib import Path
import sys, json
from decimal import Decimal


def conditions(r):
    def liste(a, b):
        return " | ".join(sorted((r.get(a) or {}).get(b) or []))

    champs = (
        r.get("formePrix"),
        liste("techniques", "technique"),
        liste("typesPrix", "typePrix"),
        liste("modalitesExecution", "modaliteExecution"),
    )
    return champs if all(champs) else None


def paires(p):
    with p.open() as f:
        return choisir(
            (json.loads(l, parse_float=Decimal) for l in f),
            conditions=conditions,
            nombre=20,
            fonctions={
                k: v
                for k, v in FONCTIONS.items()
                if k
                not in {
                    "collecte déchets",
                    "papier reprographie",
                    "copieurs en location",
                }
            },
        )


if __name__ == "__main__":
    rr = paires(Path(sys.argv[1]) / "selection")
    if len(rr) != 40:
        raise ValueError(len(rr))
    ecrire("strictes.csv", rr)
