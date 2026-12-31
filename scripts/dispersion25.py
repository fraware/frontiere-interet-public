"""Relecture des mesures individuelles de deux matrices, échecs inclus."""

import json, re, sys
from pathlib import Path
from statistics import median
from scripts.echantillons import lire, ecrire

JOBS = [
    [163620628610, "reprise (2, ubuntu-24.04, 24.24.0)"],
    [163620629087, "reprise (2, ubuntu-24.04, 26.12.1)"],
    [163620629196, "reprise (1, ubuntu-24.04, 26.12.1)"],
    [163620629259, "reprise (1, ubuntu-22.04, 26.12.1)"],
    [163620629261, "reprise (1, ubuntu-24.04, 24.24.0)"],
    [163620629310, "reprise (2, ubuntu-22.04, 24.24.0)"],
    [163620629453, "reprise (1, ubuntu-22.04, 24.24.0)"],
    [163620629462, "reprise (2, ubuntu-22.04, 26.12.1)"],
    [163624343657, "reprise (1, ubuntu-24.04, 24.24.0)"],
    [163624343954, "reprise (2, ubuntu-22.04, 24.24.0)"],
    [163624344026, "reprise (1, ubuntu-24.04, 26.12.1)"],
    [163624344056, "reprise (1, ubuntu-22.04, 26.12.1)"],
    [163624344241, "reprise (2, ubuntu-24.04, 24.24.0)"],
    [163624344330, "reprise (1, ubuntu-22.04, 24.24.0)"],
    [163624344343, "reprise (2, ubuntu-22.04, 26.12.1)"],
    [163624344493, "reprise (2, ubuntu-24.04, 26.12.1)"],
]


def extraire(p):
    archives = {x["id"]: x["sha256"] for x in lire("reprise19.csv")}
    vus = set()
    for i, (job, nom) in enumerate(JOBS):
        run = 52854634290 if i < 8 else 52855722200
        essai, os, node = nom[9:-1].split(", ")
        s = (p / f"{job}.log").read_text()
        (worker,) = re.findall(r"Worker ID: \{([a-f0-9-]+)\}", s)
        if worker in vus:
            raise ValueError(worker)
        vus.add(worker)
        ids = set()
        for ligne in re.findall(r" MESURE24 (\{[^\n]+\})", s):
            x = json.loads(ligne)
            if (
                x["archive"] != archives[x["id"]]
                or x["id"] in ids
                or x["node"] != "v" + node
            ):
                raise ValueError(x)
            ids.add(x["id"])
            statut = x.get("controle_negatif") or (
                "succès" if x["code"] == 0 else "échec"
            )
            yield dict(
                run=run,
                job=job,
                worker=worker,
                os=os,
                node=node,
                essai=essai,
                application=x["id"],
                sha256=x["archive"],
                npm=x["npm"],
                statut=statut,
                **{
                    k: x.get(k, "")
                    for k in (
                        "preparation_s",
                        "installation_s",
                        "construction_et_base_s",
                        "controle_s",
                        "total_s",
                    )
                },
                source=f"https://github.com/fraware/frontiere-interet-public/actions/runs/{run}/job/{job}",
            )
        if ids != archives.keys():
            raise ValueError(job)


def dispersion(t):
    for app, os, node in sorted({(x["application"], x["os"], x["node"]) for x in t}):
        v = [x for x in t if (x["application"], x["os"], x["node"]) == (app, os, node)]
        a = [float(x["total_s"]) for x in v if x["statut"] == "succès"]
        yield dict(
            application=app,
            os=os,
            node=node,
            essais=len(v),
            reussites=len(a),
            minimum=min(a) if a else "",
            mediane=round(median(a), 3) if a else "",
            maximum=max(a) if a else "",
        )


if __name__ == "__main__":
    t = list(extraire(Path(sys.argv[1])))
    ecrire("machines25.csv", t)
    ecrire("dispersion25.csv", list(dispersion(t)))
