"""Revalider les retours du panel figé contre le BOAMP, séparément des prévisions."""

from scripts.echantillons import lire, ecrire
from scripts.collecte12 import collecter
from scripts.suivi_sepia import normaliser
from pathlib import Path
import sys, json, hashlib


def produire(p):
    t = [x for x in lire("contrats24.csv") if x["retour"]]
    collecter(p, sorted({x["retour"] for x in t}))
    for x in t:
        a = json.loads((p / (x["avis"] + ".json")).read_bytes())
        b = (p / (x["retour"] + ".json")).read_bytes()
        r = json.loads(b)
        if (r["idweb"], r["dateparution"][:10]) != (x["retour"], x["observe"]):
            raise ValueError(x)
        yield dict(
            origine=x["avis"],
            retour=x["retour"],
            date=x["observe"],
            nature=r["nature"],
            objet_identique=int(normaliser(a["objet"]) == normaliser(r["objet"])),
            acheteur_identique=int(
                normaliser(a["nomacheteur"]) == normaliser(r["nomacheteur"])
            ),
            sha256=hashlib.sha256(b).hexdigest(),
        )


if __name__ == "__main__":
    ecrire("retours24.csv", list(produire(Path(sys.argv[1]))))
