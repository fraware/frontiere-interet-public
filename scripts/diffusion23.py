"""Tester la fin de diffusion contre des dates connues sans remplacer une échéance."""

from scripts.echantillons import lire, ecrire
from pathlib import Path
from collections import defaultdict, Counter
from datetime import date
import hashlib, json, sys


def produire(p):
    groupes = defaultdict(Counter)
    detail = []
    for m in range(1, 13):
        for x in lire(f"boamp_{m:02}_23.csv"):
            if x["large"] != "1":
                continue
            raw = (p / (x["avis"] + ".json")).read_bytes()
            if hashlib.sha256(raw).hexdigest() != x["sha256"]:
                raise ValueError(x["avis"])
            d = json.loads(raw)
            fin = (d["datefindiffusion"] or "")[:10]
            if fin:
                date.fromisoformat(fin)
            if x["strict"] == "0":
                statut = "inconnue"
                limite = ""
            elif x["limite"] and x["reception"] and x["limite"] != x["reception"]:
                statut = "conflit"
                limite = ""
            else:
                statut = "connue"
                limite = x["limite"] if x["ancien"] == "1" else x["reception"]
            c = groupes[
                "janvier-août" if m <= 8 else "septembre-décembre", x["famille"]
            ]
            c[statut] += 1
            if limite and fin:
                c["controle"] += 1
                c["accord"] += int(limite == fin)
            if statut == "inconnue":
                c["indice"] += int(fin > x["date"])
            if statut != "connue" or limite != fin:
                detail.append(
                    dict(
                        avis=x["avis"],
                        famille=x["famille"],
                        statut=statut,
                        diffusion=fin,
                        limite=x["limite"],
                        reception=x["reception"],
                    )
                )
    ecrire("indices23.csv", detail)
    ecrire(
        "diffusion23.csv",
        [
            dict(
                periode=k[0],
                famille=k[1],
                **{
                    a: c[a]
                    for a in (
                        "connue",
                        "conflit",
                        "inconnue",
                        "controle",
                        "accord",
                        "indice",
                    )
                },
            )
            for k, c in sorted(groupes.items())
        ],
    )


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
