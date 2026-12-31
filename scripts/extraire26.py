"""Extraction reproductible des titulaires et des termes futurs du fichier national."""

import hashlib, sys, json
from pathlib import Path
from datetime import date
from decimal import Decimal
from scripts.notifications25 import SHA, normaliser, lire
from scripts.durees21 import cible


def extraire(p):
    import ijson

    indices = {int(x["rang"]): x for x in lire("notifications25.csv")}
    with (
        (p / "national").open("rb") as f,
        (p / "futur").open("w") as fut,
        (p / "titulaires").open("w") as tit,
    ):
        if hashlib.file_digest(f, "sha1").hexdigest() != SHA:
            raise ValueError("version DECP")
        f.seek(0)
        for i, d in enumerate(ijson.items(f, "marches.item"), 1):
            if i in indices:
                if str(d["id"]) != indices[i]["marche"]:
                    raise ValueError(i)
                print(json.dumps([i, d["titulaires"]], default=str), file=tit)
            n = str(d.get("dateNotification") or "")[:10]
            if (
                not "2021" <= n < "2025"
                or len(str(d.get("datePublicationDonnees") or "")) != 10
            ):
                continue
            if not n <= str(d.get("datePublicationDonnees")) <= "2026-12-30":
                continue
            if str(d.get("dureeMois")) not in (
                "36",
                "48",
                "60",
                "72",
                "36.0",
                "48.0",
                "60.0",
                "72.0",
            ):
                continue
            m = int(Decimal(str(d["dureeMois"])))
            fin = cible(date.fromisoformat(n), m)
            if not date(2027, 4, 1) <= fin <= date(2027, 12, 31):
                continue
            t = normaliser(str(d.get("objet") or ""))
            if not any(
                w in t
                for w in [
                    "assainissement",
                    "eclairage public",
                    "eau potable",
                    "bornes de recharge",
                    "reseaux humides",
                ]
            ):
                continue
            print(
                json.dumps(
                    [
                        i,
                        n,
                        m,
                        str(fin),
                        d["acheteur.id"],
                        d["id"],
                        d["objet"],
                        d["datePublicationDonnees"],
                    ],
                    default=str,
                    ensure_ascii=False,
                ),
                file=fut,
            )


if __name__ == "__main__":
    extraire(Path(sys.argv[1]))
