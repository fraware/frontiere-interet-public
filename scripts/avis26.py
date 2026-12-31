"""Relecture intégrale des paires au seuil haut par l'API DILA."""

from scripts.echantillons import lire, ecrire
from scripts.collecte12 import collecter
from scripts.fonctions26 import acheteur, normaliser
import hashlib, json, sys
from pathlib import Path


def verifier(p):
    t = lire("candidats26.csv")
    ids = sorted({x[k] for x in t for k in ("origine", "retour")})
    collecter(p, ids)
    for k in ids:
        b = (p / (k + ".json")).read_bytes()
        x = json.loads(b)
        if x["idweb"] != k or not x["donnees"]:
            raise ValueError(k)
        occurrences = 0
        for a in t:
            for role, titre in [("origine", "initial"), ("retour", "suivant")]:
                if a[role] != k:
                    continue
                if (
                    normaliser(a[titre]) != normaliser(x["objet"])
                    or acheteur(a["acheteur"]) != acheteur(x["nomacheteur"])
                    or (role == "retour" and x["dateparution"] != a["date"])
                ):
                    raise ValueError(k)
                occurrences += 1
        yield dict(
            avis=k,
            acheteur=x["nomacheteur"],
            date=x["dateparution"],
            apparitions=occurrences,
            source=x["url_avis"],
            sha256=hashlib.sha256(b).hexdigest(),
        )


if __name__ == "__main__":
    ecrire("avis26.csv", list(verifier(Path(sys.argv[1]) / "bo")))
