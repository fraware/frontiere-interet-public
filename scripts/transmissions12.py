"""Recenser les marchés où la transmission figure explicitement dans le libellé."""

from scripts.paires11 import flux, normaliser
from scripts.echantillons import ecrire
from pathlib import Path
import re, sys


def recenser(base):
    for m, i, r in flux(base):
        o = normaliser(r.get("objet") or "")
        if not re.search(
            "^formation de formateurs|^le marche a pour objet la fourniture de prestations de transferts de competences avances",
            o,
        ):
            continue
        yield dict(
            mois=m,
            rang=i,
            acheteur=r["acheteur"]["id"],
            marche=r["id"],
            notification=r["dateNotification"],
            objet=r["objet"],
            montant_declare=r.get("montant"),
            forme=r.get("formePrix"),
            duree=r.get("dureeMois"),
            technique=" | ".join((r.get("techniques") or {}).get("technique", [])),
            cout_observe="inconnu",
        )


if __name__ == "__main__":
    ecrire("transmissions.csv", list(recenser(Path(sys.argv[1]))))
