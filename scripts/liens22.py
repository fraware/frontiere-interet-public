"""Recherche inverse des références BOAMP, indépendamment du filtre textuel."""

from scripts.collecte12 import appel, collecter, lire
import sys, json
from pathlib import Path


def chercher(p):
    ids = sorted(
        {x[k] for x in lire("perimetres21.csv") for k in ("origine", "retour")}
    )
    out = []
    for i in range(0, len(ids), 10):
        a = appel(
            dict(
                where="annonce_lie in ("
                + ",".join("'" + k + "'" for k in ids[i : i + 10])
                + ")",
                select="idweb,nature,annonce_lie",
                limit=100,
            )
        )
        assert len(a["results"]) == a["total_count"]
        out.extend(a["results"])
    (p / "inverse").write_text(json.dumps(out))
    print(len(out), flush=True)
    collecter(p / "bo", sorted(set(d["idweb"] for d in out)))


if __name__ == "__main__":
    chercher(Path(sys.argv[1]))
