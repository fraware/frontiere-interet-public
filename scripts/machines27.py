"""Rapprocher chaque mesure isolée de la mesure initiale du même travailleur."""

import sys, json
from pathlib import Path
from scripts.echantillons import lire, ecrire


def extraire(p):
    sources = {x["id"]: x["sha256"] for x in lire("reprise19.csv")}
    for job, os in [(163963317897, "22.04"), (163963318274, "24.04")]:
        donnees = (p / f"{job}.log").read_text()
        if "Interfaces ['lo']" not in donnees:
            raise ValueError(job)

        def etape(n):
            t = [
                json.loads(l.split(n + " ")[1])
                for l in donnees.splitlines()
                if " " + n + " {" in l
            ]
            if len(t) != 3 or {x["id"]: x["archive"] for x in t} != sources:
                raise ValueError(job)
            return {x["id"]: x for x in t}

        avant, apres = etape("MESURE24"), etape("AUTONOMIE27")
        if len(set(x["ressources"] for x in apres.values())) != 1:
            raise ValueError(job)
        for k, v in apres.items():
            yield dict(
                job=job,
                ubuntu=os,
                machine=avant[k]["machine"],
                initial_s=avant[k]["total_s"],
                initial_code=avant[k]["code"],
                **v,
            )


if __name__ == "__main__":
    ecrire("machines27.csv", list(extraire(Path(sys.argv[1]))))
