"""Recherche large, conservant le rang dans chaque édition nationale."""

import re, json, hashlib, sys, unicodedata
from pathlib import Path
from scripts.echantillons import lire


def cle(s):
    return re.sub("[^a-z0-9]", "", unicodedata.normalize("NFKD", str(s).lower()))


MOTIFS = re.compile(
    "t04154|sogethec|517652038|vezins|comnetwork|stopamiante|848223699|lesgor|nottelet|coveris|unisols?|1791055|22003t03|tokheim|acoua|bourgoinjallieu|artbatsystem|riantec|chateaudun|busigny|lehameau|20692955|rejetsaqueux|150155r|pierrefonds|cimonconsortium|mortefontaine|artisal|210100533|212602817|2126000|212800882|216902569|213001886|213000078|2120010|poullain|bfmconstruction|marquand|chanut|cnim|ileva|bernay|alescevennes|mursrideaux|jeanmace|1825[0-9][0-9][0-9]|16644104|13870087|5603954|1814691|660000|212800880"
)


def extraire(x, p):
    import ijson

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
            ident = str(r.get("acheteur.id") or (r.get("acheteur") or {}).get("id"))
            if MOTIFS.search(
                cle(
                    (
                        r.get("id"),
                        ident,
                        r.get("objet"),
                        r.get("titulaires"),
                        r.get("montant"),
                        r.get("acheteur"),
                    )
                )
            ):
                yield dict(edition=x["nom"], rang=i, siret=ident, ligne=r)
        if i != int(x["total"]):
            raise ValueError(i)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    for x in lire("editions29.csv"):
        p = root / x["nom"]
        if sys.argv[2:] and p.name not in sys.argv[2:]:
            continue
        with p.with_suffix(".tmp").open("w") as fout:
            for a in extraire(x, p):
                print(json.dumps(a, ensure_ascii=False, default=str), file=fout)
        p.with_suffix(".tmp").replace(p.with_suffix(".jl"))
