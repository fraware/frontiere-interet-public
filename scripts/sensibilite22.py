"""Conserver la cohorte initiale et faire varier seulement la définition du retour."""

from scripts.previsions22 import bilan
from scripts.echantillons import lire, ecrire
from pathlib import Path
import json, re, sys


def produire(p):
    t = lire("previsions22.csv")
    a = []
    for r in lire("omissions22.csv"):
        if r["nature"] != "APPEL_OFFRE":
            continue
        z = json.loads((p / "bo" / (r["autre"] + ".json")).read_bytes())
        dates = re.findall(r'"RECEPT_OFFRES"\s*:\s*"(\d{4}-\d\d-\d\d)', z["donnees"])
        a.append(
            dict(
                avis=r["avis"],
                autre=r["autre"],
                date=r["date"],
                reception=min((x for x in dates if x > r["date"]), default=""),
            )
        )
    ecrire("candidats22.csv", a)
    scores = []
    for mode in ("reception", "nature"):
        d = {x["avis"]: x.copy() for x in t}
        for r in a:
            if mode == "reception" and not r["reception"]:
                continue
            x = d[r["avis"]]
            if not x["observe"] or x["observe"] > r["date"]:
                x.update(observe=r["date"], retour=r["autre"])
        for x in bilan(list(d.values())):
            scores.append(dict(definition=mode, **x))
    ecrire("sensibilite22.csv", scores)


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
