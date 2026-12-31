"""Revalider les 36 empreintes et les références aux appels avant de rapprocher les ouvrages."""

from scripts.echantillons import lire, ecrire
from pathlib import Path
import json, sys, hashlib


def produire(p):
    a = {x["origine"]: x for x in lire("perimetres21.csv")}
    b = {
        (x["avis"], x["resultat"]): x
        for x in lire("decisions22.csv")
        if x["retenu"] == "1"
    }
    c = {x["origine"]: x for x in lire("ouvrages23.csv")}
    for x in lire("appariements22.csv"):
        k = x["origine"]
        for cle, resultat, h in [
            ("origine", "resultat_initial", "initial_sha"),
            ("retour", "resultat_retour", "retour_sha"),
        ]:
            i, j = x[cle], x[resultat]
            for avis, empreinte in ((i, a[k][h]), (j, b[i, j]["sha256"])):
                raw = (p / (avis + ".json")).read_bytes()
                d = json.loads(raw)
                if d["idweb"] != avis or hashlib.sha256(raw).hexdigest() != empreinte:
                    raise ValueError(avis)
            if i not in d["annonce_lie"] or d["nature"] != "ATTRIBUTION":
                raise ValueError(j)
            yield dict(
                origine=k,
                territoire=c[k]["territoire"],
                cote=cle,
                avis=i,
                attribution=j,
                noms=b[i, j]["titulaires"],
                ouvrage_rattache_par_acte="non établi",
                source="https://www.boamp.fr/pages/avis/?q=idweb:" + j,
            )


if __name__ == "__main__":
    ecrire("liens23.csv", list(produire(Path(sys.argv[1]))))
