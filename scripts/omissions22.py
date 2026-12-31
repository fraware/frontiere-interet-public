"""Chercher des retours exacts que le filtre des dates limites aurait exclus."""

from scripts.retours21 import cohortes, normaliser
from scripts.collecte12 import collecter
from scripts.echantillons import ecrire
from pathlib import Path
from datetime import date
from collections import Counter
import json, sys, hashlib


def chercher(p):
    a = {(x["acheteur"], x["objet"]): x for x in cohortes(p / "reseaux")}
    b = []
    c = Counter()
    n = Counter()
    for r in map(json.loads, (p / "reseaux").open()):
        d = r["date_parution"]
        n[d[:7]] += 1
        if r["date_limite_reponse"] and r["date_limite_reponse"][:10] > d:
            c[d[:7]] += 1
            continue
        x = a.get((normaliser(r["acheteur"]), normaliser(r["objet"])))
        if x and 270 <= (date.fromisoformat(d) - x["publication"]).days <= 1643:
            b.append((x["origine"], r["id"], d))
    ecrire(
        "couverture22.csv",
        [dict(mois=k, extraits=n[k], date_future=c[k]) for k in sorted(n)],
    )
    print(len(b), flush=True)
    collecter(p / "bo", sorted({x[1] for x in b}))
    for i, j, d in b:
        f = (p / "bo" / (j + ".json")).read_bytes()
        z = json.loads(f)
        assert j == z["idweb"] and d == z["dateparution"][:10]
        yield dict(
            avis=i,
            autre=j,
            date=d,
            nature=z["nature"],
            sousnature=z["sousnature"],
            sha256=hashlib.sha256(f).hexdigest(),
        )


if __name__ == "__main__":
    ecrire("omissions22.csv", list(chercher(Path(sys.argv[1]))))
