"""Engager les frais de recherche seulement si la valeur attendue est positive."""

import json, hashlib, sys
from datetime import date, timedelta
from pathlib import Path
from decimal import Decimal
from scripts.echantillons import lire, ecrire, DOSSIER
from scripts.evaluer26 import evaluer


def decisions(registre, notes):
    for x, y in zip(registre, notes, strict=True):
        if x["siren"] != y["siren"] or (y["observe"] in (0, 1)) != (
            y["statut"] == "évaluable"
        ):
            raise ValueError("appariement ou censure")
        for cout in (10, 20, 30):
            for modele in ("probabilite", "reference", "silence"):
                p = Decimal(x.get(modele, "0") if modele == "silence" else x[modele])
                if not 0 <= p <= 1:
                    raise ValueError(p)
                alerte = int(1000 * p > cout)
                yield dict(
                    contrat=x["contrat"],
                    date_min=date.fromisoformat(x["fin"]) + timedelta(days=30),
                    modele=modele,
                    cout=cout,
                    gain=1000,
                    p=p,
                    alerte=alerte,
                    engagement=alerte * cout,
                    net=(
                        alerte * (1000 * y["observe"] - cout)
                        if y["statut"] == "évaluable"
                        else ""
                    ),
                    **y,
                )


def calcul(d, jour):
    for nom, h in json.loads((DOSSIER / "gel26.json").read_text()).items():
        if hashlib.sha256((DOSSIER / nom).read_bytes()).hexdigest() != h:
            raise ValueError(nom)
    t = lire("registre26.csv")
    return list(decisions(t, evaluer(t, d, jour)))


if __name__ == "__main__":
    ecrire("seuils30.csv", calcul(Path(sys.argv[1]), date.fromisoformat(sys.argv[2])))
