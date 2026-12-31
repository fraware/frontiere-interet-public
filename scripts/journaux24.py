"""Reconstituer les chronométrages à partir des deux journaux GitHub Actions."""

import json, re, sys
from pathlib import Path
from scripts.echantillons import ecrire, lire

RUN = "https://github.com/fraware/frontiere-interet-public/actions/runs/52815959118"


def extraire(p):
    travailleurs = set()
    archives = {x["id"]: x["sha256"] for x in lire("reprise19.csv")}
    for job in ("163489316660", "163489317034"):
        s = (p / (job + ".log")).read_text()
        (worker,) = re.findall(r"Worker ID: \{([a-f0-9-]+)\}", s)
        if worker in travailleurs:
            raise ValueError("machine déjà utilisée")
        travailleurs.add(worker)
        mesures = re.findall(r"(\d{4}-\d\d-\d\dT[0-9:.]+Z) MESURE24 (\{[^\n]+\})", s)
        if len(mesures) != 3:
            raise ValueError(job)
        vus = set()
        for instant, ligne in mesures:
            x = json.loads(ligne)
            if x["id"] in vus or x["archive"] != archives[x["id"]] or x["code"] != 0:
                raise ValueError(x["id"])
            vus.add(x["id"])
            yield dict(
                job=job, worker=worker, instant=instant, **x, source=RUN + "/job/" + job
            )


if __name__ == "__main__":
    ecrire("machines24.csv", list(extraire(Path(sys.argv[1]))))
