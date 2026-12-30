"""Reclasser le sous-corpus 2022 par identifiant, nature et date des offres."""

from scripts.echantillons import lire, ecrire
from scripts.suivi_sepia import normaliser
from scripts.retours21 import series
from pathlib import Path
from collections import Counter
import json, re, sys, hashlib
from datetime import date


def relire(p):
    for a in map(json.loads, (p / "reseaux").open()):
        d = a["date_parution"]
        if not d.startswith("2022"):
            continue
        k = a["id"]
        b = (p / "bo" / (k + ".json")).read_bytes()
        x = json.loads(b)
        if (
            x["idweb"],
            x["dateparution"][:10],
            normaliser(x["objet"]),
            normaliser(x["nomacheteur"]),
        ) != (k, d, normaliser(a["objet"]), normaliser(a["acheteur"])):
            raise ValueError(k)
        dates = sorted(
            {
                v
                for v in re.findall(
                    r'"RECEPT_OFFRES"\s*:\s*"(\d{4}-\d\d-\d\d)', x["donnees"]
                )
                if date.fromisoformat(v) > date.fromisoformat(d)
            }
        )
        initial = (a["date_limite_reponse"] or "")[:10]
        yield dict(
            avis=k,
            date=d,
            nature=x["nature"],
            famille=x["famille"],
            limite=initial,
            reception=" | ".join(dates),
            ancien=int(initial > d),
            strict=int(
                x["nature"] == "APPEL_OFFRE" and (initial > d or len(dates) == 1)
            ),
            large=int(x["nature"] == "APPEL_OFFRE"),
            sha256=hashlib.sha256(b).hexdigest(),
        )


def produire(p):
    t = list(relire(p))
    if len({x["avis"] for x in t}) != 8597:
        raise ValueError("population incomplète")
    bilan = []
    for m in range(1, 13):
        a = [x for x in t if int(x["date"][5:7]) == m]
        ecrire(f"boamp_{m:02}_23.csv", a)
        bilan.append(
            dict(
                mois=m,
                extraits=len(a),
                **{k: sum(r[k] for r in a) for k in ("ancien", "strict", "large")},
                autres_avec_date=sum(x["ancien"] and not x["large"] for x in a),
            )
        )
    ecrire("couverture23.csv", bilan)


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
