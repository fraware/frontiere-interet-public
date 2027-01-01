"""Reconstituer les listes d’apprentissage complètes pour des cas de contrôle."""

import sys
from pathlib import Path
from statistics import mean
from scripts.entrainement29 import construire, lire


def verifier(p):
    t = construire(p)
    cible = {x["avis"] for x in lire("rares27.csv")}
    sorties = [x for x in lire("retraits29.csv") if x["methode"] == "rare1"]
    groupes = [x for x in sorties if x["exclusion"] == "cle"]
    for r in [
        min(groupes, key=lambda x: int(x["n"])),
        max(groupes, key=lambda x: int(x["abstentions"])),
        *[x for x in sorties if x["exclusion"] != "cle"],
    ]:
        restants = [x for x in t if x.get(r["exclusion"]) != r["bloc"]]
        pertes = []
        abst = 0
        for x in restants:
            if x["avis"] not in cible:
                continue
            u = [
                a
                for a in restants
                if a["cle"] != x["cle"] and (x["ouverture"] - a["ouverture"]).days > 210
            ]
            if not any(a["groupe"] == x["groupe"] for a in u):
                abst += 1
                continue
            pertes.append((x["y"] - (1 + sum(a["y"] for a in u)) / (100 + len(u))) ** 2)
        if (len(pertes), abst, round(mean(pertes), 10)) != (
            int(r["n"]),
            int(r["abstentions"]),
            float(r["brier"]),
        ):
            raise ValueError(r)
        print(r["exclusion"], r["bloc"], len(pertes))


if __name__ == "__main__":
    verifier(Path(sys.argv[1]))
