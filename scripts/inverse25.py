"""Recherche exhaustive des avis liés, par paquets contrôlés et réutilisables."""

from scripts.collecte12 import appel, collecter, lire
import sys, json, hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor


def chercher(p, ids):
    p.mkdir(parents=True, exist_ok=True)

    def lot(cles):
        nom = p / (hashlib.sha256(",".join(cles).encode()).hexdigest() + ".json")
        if not nom.exists():
            a = appel(
                dict(
                    where="annonce_lie in ("
                    + ",".join("'" + k + "'" for k in cles)
                    + ")",
                    select="idweb,nature,annonce_lie",
                    limit=100,
                )
            )
            if a["total_count"] > 100 and len(cles) > 1:
                n = len(cles) // 2
                return lot(cles[:n]) + lot(cles[n:])
            if a["total_count"] != len(a["results"]):
                raise ValueError(cles)
            nom.write_text(json.dumps(a))
        a = json.loads(nom.read_text())
        if a["total_count"] != len(a["results"]) or any(
            not set(cles).intersection(x["annonce_lie"]) for x in a["results"]
        ):
            raise ValueError(nom)
        return a["results"]

    with ThreadPoolExecutor(3) as pool:
        return [
            v
            for rows in pool.map(lot, [ids[i : i + 35] for i in range(0, len(ids), 35)])
            for v in rows
        ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    for name, ids in [
        (
            "marches",
            sorted(x["avis"] for x in lire("contrats24.csv") if x["prolongee"]),
        ),
        (
            "dates",
            sorted(x["avis"] for x in lire("formulaires24.csv") if not x["limite"]),
        ),
    ]:
        t = chercher(p / "lots", ids)
        (p / name).write_text(json.dumps(t))
        u = sorted(
            {x["idweb"] for x in t if name == "dates" or x["nature"] == "ATTRIBUTION"}
        )
        print(name, len(t), len(u), flush=True)
        collecter(p / "lies", u)
