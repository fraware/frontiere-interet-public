"""Rejeu rétrospectif avec abstention et dénominateur complet."""

from scripts.retours21 import cohortes
from scripts.durees21 import cible, duree
from scripts.echantillons import ecrire
from pathlib import Path
from datetime import date, timedelta
import sys, json, hashlib


def lignes(p):
    for x in cohortes(p / "reseaux"):
        k = x["origine"]
        d = x["publication"]
        if d + timedelta(days=1643) > date(2026, 9, 30):
            raise ValueError(d)
        b = (p / "bo" / (k + ".json")).read_bytes()
        r = json.loads(b)
        if r["idweb"] != k or r["dateparution"][:10] != str(d):
            raise ValueError((k, d, r["dateparution"]))
        m, t = duree(r["donnees"])
        yield dict(
            avis=k,
            date=d,
            mois=m,
            explicite=int(t.startswith("durée")),
            cible=cible(d, m),
            retour=x["retour"],
            observe=x["date_retour"],
            sha256=hashlib.sha256(b).hexdigest(),
        )


def bilan(t):
    for j in [30, 90, 180]:
        for mode in ["aucune", "12", "24", "36", "48", "mixte", "explicite"]:
            n = ok = mal = absent = 0
            for x in t:
                if mode == "aucune" or (
                    mode == "explicite" and not int(x["explicite"])
                ):
                    continue
                n += 1
                d = cible(
                    date.fromisoformat(str(x["date"])),
                    int(mode if mode.isdigit() else x["mois"]),
                )
                if not x["observe"]:
                    absent += 1
                elif abs((date.fromisoformat(x["observe"]) - d).days) <= j:
                    ok += 1
                else:
                    mal += 1
            obs = sum(bool(x["observe"]) for x in t)
            yield dict(
                regle=mode,
                tolerance=j,
                series=len(t),
                observes=obs,
                alertes=n,
                justes=ok,
                mal_datees=mal,
                sans_retour=absent,
                retours_sans_alerte=obs - ok - mal,
                precision=round(ok / n, 6) if n else "",
                rappel=round(ok / obs, 6) if obs else "",
            )


if __name__ == "__main__":
    t = list(lignes(Path(sys.argv[1])))
    ecrire("previsions22.csv", t)
    ecrire("scores22.csv", list(bilan(t)))
