"""Extraction par famille CPV avant examen de l'identité des titulaires."""

from pathlib import Path
import hashlib, json, sys
from scripts.echantillons import lire


def extraire(d, dest):
    import ijson

    with dest.open("x") as out:
        for x in lire("editions29.csv"):
            p = d / x["nom"]
            with p.open("rb") as f:
                if (
                    p.stat().st_size != int(x["octets"])
                    or hashlib.file_digest(f, "sha1").hexdigest() != x["sha1"]
                ):
                    raise ValueError(p)
                f.seek(0)
                prefix = (
                    "marches.item"
                    if x["nom"] in ("decp-2019.json", "decp-2022.json")
                    else "marches.marche.item"
                )
                for i, r in enumerate(ijson.items(f, prefix), 1):
                    a = str(
                        r.get("acheteur.id") or (r.get("acheteur") or {}).get("id")
                    )[:9]
                    objet = str(r.get("objet", "")).lower()
                    if (
                        (
                            a.startswith("21")
                            and str(r.get("codeCPV", "")).startswith("31")
                        )
                        or (
                            a == "212800882"
                            and any(s in objet for s in ["mace", "macé", "fontaine"])
                        )
                        or (
                            a == "200085108"
                            and ("gnc" in objet or "22003" in str(r.get("id")))
                        )
                    ):
                        print(
                            json.dumps(
                                dict(edition=p.name, rang=i, acheteur=a, ligne=r),
                                default=str,
                                ensure_ascii=False,
                            ),
                            file=out,
                        )
                if i != int(x["total"]):
                    raise ValueError(p)
                print(p, i, flush=True)


if __name__ == "__main__":
    extraire(*map(Path, sys.argv[1:]))
