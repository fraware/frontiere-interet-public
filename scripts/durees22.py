"""Restreindre le signal aux durées de l’objet et de l’accord-cadre sans ambiguïté."""

from scripts.previsions22 import bilan
from scripts.echantillons import lire, ecrire
from pathlib import Path
import sys, json


def valeurs(d):
    if isinstance(d, list):
        for v in d:
            yield from valeurs(v)
    elif isinstance(d, dict):
        for k, v in d.items():
            if k in ("DUREE_AN", "DUREE_MOIS") and str(v).isdigit():
                yield int(v) * (12 if k == "DUREE_AN" else 1)
            else:
                yield from valeurs(v)


def produire(p):
    t = lire("previsions22.csv")
    a = []
    for x in t:
        if x["explicite"] == "0":
            continue
        r = json.loads((p / "bo" / (x["avis"] + ".json")).read_bytes())
        d = json.loads(r["donnees"])
        o = d["OBJET"]
        v = set(valeurs([o.get(k) for k in ("DUREE_DELAI", "ACCORD_CADRE")]))
        ok = len(v) == 1 and 12 <= min(v) <= 48
        m = min(v) if ok else 36
        a.append(
            dict(
                avis=x["avis"],
                durees=" ".join(map(str, sorted(v))),
                retenu=int(ok),
                mois=m,
                validite_offre_eligible=int(
                    any(
                        12 <= z <= 48
                        for z in valeurs(
                            d.get("CONDITION_DELAI", {}).get("VALIDITE_OFFRE")
                        )
                    )
                ),
            )
        )
        x.update(explicite=int(ok), mois=m)
    ecrire("filtre22.csv", a)
    ecrire("scores_filtres22.csv", list(bilan(t)))


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
