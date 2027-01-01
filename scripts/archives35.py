"""Recherche par identifiants candidats, indépendante des motifs textuels du cycle 34."""

from pathlib import Path
import hashlib, json, re, sys
from scripts.echantillons import lire

VENDEURS = set(
    "398521070 443422605 799903323 308403955 410335855 480937366 821273851 434015871 478040561 393206735 304476047 394907463 447754086 810102509 345250815 790182786 790184675 402917009 525520227 956500367 824484653 517652038 345351183".split()
)
ACHETEURS = set(
    "200045342 215901182 263000176 212800882 214001513 216004275 210205050 216902569 210100533 200085108".split()
)


def extraire(d, x, out):
    import ijson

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
            a = str(r.get("acheteur.id") or (r.get("acheteur") or {}).get("id"))[:9]
            t = "".join(str(r.get("titulaires", "")).split())
            ids = {k[:9] for k in re.findall(r"(?<!\d)\d{9}(?:\d{5})?(?!\d)", t)}
            if (
                (
                    a
                    in {
                        "265613349",
                        "262000094",
                        "229850003",
                        "200008712",
                        "222702292",
                        "287500078",
                        "243300316",
                    }
                    and any(
                        w in str(r.get("objet", "")).lower()
                        for w in [
                            "riantec",
                            "port louis",
                            "port-louis",
                            "hameau",
                            "bernay",
                            "sondage",
                            "abri",
                            "rejets",
                            "150155",
                            "mairie",
                            "hôtel de ville",
                        ]
                    )
                )
                or a in ACHETEURS
                or ids & VENDEURS
                or any(
                    q in t.lower()
                    for q in [
                        "verdiconseilmidi",
                        "cimonconsortium",
                        "cnimenvironnement",
                    ]
                )
            ):
                print(
                    json.dumps(
                        dict(
                            edition=p.name,
                            rang=i,
                            acheteur=a,
                            entreprises=sorted(ids),
                            ligne=r,
                        ),
                        default=str,
                        ensure_ascii=False,
                    ),
                    file=out,
                )
        if i != int(x["total"]):
            raise ValueError(i)


if __name__ == "__main__":
    d, dest = map(Path, sys.argv[1:])
    dest.mkdir(exist_ok=True)
    for x in sorted(lire("editions29.csv"), key=lambda x: x["nom"]):
        p = dest / (x["nom"] + "l")
        with p.with_suffix(".tmp").open("w") as f:
            extraire(d, x, f)
        p.with_suffix(".tmp").replace(p)
