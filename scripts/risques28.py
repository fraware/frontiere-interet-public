"""Sensibilité conditionnelle à l'échantillon et aux unités récurrentes."""

from collections import defaultdict
from statistics import mean, quantiles
from random import Random
import json, sys
from pathlib import Path
from scripts.fonctions26 import acheteur
from scripts.echantillons import lire, ecrire
from scripts.rares27 import METHODES, predictions


def mesures(t, cles, n=5000):
    if len(t) != len({a["avis"] for a in t}) or not t:
        raise ValueError("avis")
    blocs = defaultdict(list)
    for i, a in enumerate(t):
        k = cles[a["avis"]]
        if not k:
            raise ValueError("acheteur inconnu")
        blocs[k].append(i)
    for m in METHODES:
        rng = Random(2801)
        pertes = [(float(a[m]) - int(a["y"])) ** 2 - int(a["y"]) for a in t]
        v = [(len(g), sum(pertes[i] for i in g)) for g in blocs.values()]
        if len(v) < 2:
            raise ValueError("trop peu de groupes")
        tirages = []
        for _ in range(n):
            z = rng.choices(v, k=len(v))
            tirages.append(sum(x[1] for x in z) / sum(x[0] for x in z))
        q = quantiles(tirages, n=40, method="inclusive")

        def retrait(cle):
            g = defaultdict(list)
            for i, a in enumerate(t):
                g[cle(a)].append(i)
            if len(g) < 2:
                raise ValueError("retrait impossible")
            return max(
                (sum(pertes) - sum(pertes[i] for i in ids)) / (len(t) - len(ids))
                for ids in g.values()
            )

        yield dict(
            methode=m,
            avis=len(t),
            acheteurs=len(v),
            evenements=sum(int(a["y"]) for a in t),
            delta=round(mean(pertes), 10),
            q025=round(q[0], 10),
            q975=round(q[-1], 10),
            pire_sans_acheteur=round(retrait(lambda a: cles[a["avis"]]), 10),
            pire_sans_annee=round(retrait(lambda a: a["ouverture"][:4]), 10),
            pire_sans_positif=round(
                max(
                    (sum(pertes) - p) / (len(t) - 1)
                    for a, p in zip(t, pertes)
                    if a["y"] == "1"
                ),
                10,
            ),
        )


if __name__ == "__main__":
    path = Path(sys.argv[1])
    t = lire("rares27.csv")
    if [{k: str(v) for k, v in x.items()} for x in predictions(path)] != t:
        raise ValueError("prédictions modifiées")
    ids = {x["avis"] for x in t}
    cles = {
        x["id"]: acheteur(x["acheteur"])
        for x in map(json.loads, path.open())
        if x["id"] in ids
    }
    ecrire("risques28.csv", list(mesures(t, cles)))
