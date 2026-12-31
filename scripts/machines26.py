"""Extraire les mesures de deux journaux GitHub Actions."""

import sys, json, re
from pathlib import Path
from scripts.echantillons import ecrire


def controles(p):
    for job in (163635777520, 163635777848):
        log = (p / f"{job}.log").read_text()
        worker = re.search(r"Worker ID: \{([0-9a-f-]+)\}", log)[1]
        dep = {}
        for ligne in log.splitlines():
            if " DEPENDANCE26 {" in ligne:
                d = json.loads(ligne.split(" DEPENDANCE26 ")[1])
                dep[d["application"]] = d
            if " MESURE24 {" in ligne:
                m = json.loads(ligne.split(" MESURE24 ")[1])
                d = dep.pop(m["id"])
                z = d["sans_base"] or ("", "", "")
                yield dict(
                    job=job,
                    worker=worker,
                    **m,
                    vide=d["vide"][0],
                    erreur=d["vide"][1],
                    vide_s=d["vide"][2],
                    rempli=d["rempli"][0],
                    rempli_s=d["rempli"][2],
                    sans_base=z[0],
                    diagnostic=z[1],
                    sans_base_s=z[2],
                )
        if dep:
            raise ValueError("essai incomplet")


if __name__ == "__main__":
    t = list(controles(Path(sys.argv[1])))
    if len(t) != 6 or len({(x["id"], x["worker"]) for x in t}) != 6:
        raise ValueError("couverture")
    ecrire("machines26.csv", t)
