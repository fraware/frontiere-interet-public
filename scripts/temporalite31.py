"""Comparer les fronts temporels des messages sans assimiler réémission et activité."""

from scripts.technique30 import developper, lectures, parc, DOSSIER, lire, ecrire
import json
from datetime import datetime


def fronts():
    ids = parc(DOSSIER / "etats22.csv")
    t = (
        list(
            developper(json.loads((DOSSIER / "instantanes28/etats.json").read_bytes()))
        )
        + lectures()
    )
    p = {x["point"]: x for x in lire("points31.csv") if x["cohorte"] == "1"}
    if set(p) != set(ids):
        raise ValueError("inventaire")
    for k, heure in [("national", "10:37:32"), ("national2", "10:41:10")]:
        t.append(
            dict(
                fin=f"2027-01-01T{heure}Z",
                points=[[p[i][k]] if p[i][k] else None for i in ids],
            )
        )
    for g in sorted({i[:5] for i in ids}):
        avant = {}
        for a in t:
            d = {
                i: datetime.fromisoformat(x[0])
                for i, x in zip(ids, a["points"], strict=True)
                if i.startswith(g) and x
            }
            u = d.keys() & avant.keys()
            fin = datetime.fromisoformat(a["fin"])
            if max(d.values()) > fin:
                raise ValueError("date future")
            yield dict(
                reseau=g,
                fin=a["fin"],
                presents=len(d),
                dernier=max(d.values()).isoformat(),
                retard_minutes=int((fin - max(d.values())).total_seconds() / 60),
                communs=len(u),
                avance=sum(d[i] > avant[i] for i in u),
                recul=sum(d[i] < avant[i] for i in u),
            )
            avant = d


if __name__ == "__main__":
    ecrire("fronts31.csv", list(fronts()))
