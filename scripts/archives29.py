"""Rechercher les deux objets dans les éditions DECP, sans additionner les éditions."""

import hashlib, json, re, sys, unicodedata
from pathlib import Path
from scripts.echantillons import ecrire


def extraire(p, source):
    import ijson

    with p.open("rb") as f:
        if (
            p.stat().st_size != source["filesize"]
            or hashlib.file_digest(f, "sha1").hexdigest() != source["checksum"]["value"]
        ):
            raise ValueError(p)
        f.seek(0)
        prefix = (
            "marches.item" if p.stem[-4:] in ("2019", "2022") else "marches.marche.item"
        )
        comptes = {"218301182": 0, "210100533": 0}
        for i, x in enumerate(ijson.items(f, prefix), 1):
            ident = str(x.get("acheteur.id") or (x.get("acheteur") or {}).get("id"))[:9]
            if ident not in comptes:
                continue
            comptes[ident] += 1
            obj = (
                unicodedata.normalize("NFKD", str(x.get("objet")))
                .encode("ascii", "ignore")
                .decode()
                .lower()
            )
            if re.search(
                (
                    "debouch|curage|assainissement"
                    if ident == "218301182"
                    else "lamp|eclair|luminaire|ampoule|lumineu"
                ),
                obj,
            ):
                print(
                    p.name,
                    i,
                    json.dumps(x, default=str, ensure_ascii=False),
                    flush=True,
                )
        return dict(
            nom=p.name,
            lien=source["url"],
            octets=p.stat().st_size,
            sha1=source["checksum"]["value"],
            total=i,
            saint=comptes["218301182"],
            bourg=comptes["210100533"],
        )


if __name__ == "__main__":
    cat = {x["title"]: x for x in json.load(open(sys.argv[1]))["resources"]}
    ecrire(
        "editions29.csv", [extraire(p, cat[p.name]) for p in map(Path, sys.argv[2:])]
    )
