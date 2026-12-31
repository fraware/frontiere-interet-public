"""Retours de consultations au même libellé. Une ligne par acheteur et objet de départ."""

from scripts.suivi_sepia import normaliser
from scripts.echantillons import ecrire
from scripts.collecte12 import collecter
from collections import defaultdict, Counter
from datetime import date, timedelta
from pathlib import Path
import json, re, sys


def series(p):
    a = defaultdict(list)
    for r in map(json.loads, p.open()):
        t = normaliser(r["objet"])
        b = normaliser(r["acheteur"])
        if (
            not r["date_limite_reponse"]
            or r["date_limite_reponse"][:10] <= r["date_parution"]
        ):
            continue
        if (
            len(t) < 28
            or not b
            or not re.search(
                r"eau potable|assainissement|eclairage public|reseaux? (?:d |de |electri|humide|sec)|bornes de recharge",
                t,
            )
        ):
            continue
        if not re.search(
            r"entretien|maintenance|exploitation|travaux|renouvellement|gestion|curage|reparation|fourniture|accord cadre|surveillance|controle",
            t,
        ):
            continue
        if re.search(r"\b(relance|infructueux|rectificatif|annulation)\b", t):
            continue
        a[b, t].append(r)
    return a


def cohortes(p):
    for (b, t), rs in sorted(series(p).items()):
        rs.sort(key=lambda r: (r["date_parution"], r["id"]))
        x = rs[0]
        d = date.fromisoformat(x["date_parution"])
        if d > date(2022, 3, 31):
            continue
        y = next(
            (
                r
                for r in rs[1:]
                if 270 <= (date.fromisoformat(r["date_parution"]) - d).days <= 1643
                and r["id"] != x["id"]
            ),
            None,
        )
        j = (date.fromisoformat(y["date_parution"]) - d).days if y else None
        yield dict(
            acheteur=b,
            objet=t,
            origine=x["id"],
            publication=d,
            retour=y["id"] if y else "",
            date_retour=y["date_parution"] if y else "",
            jours=j,
            source=x["avis"],
            suite=y["avis"] if y else "",
            archive_initiale=x["sha"],
            archive_suite=y["sha"] if y else "",
        )


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = list(cohortes(p / "reseaux"))
    v = [r for r in t if r["retour"]]
    print(len(t), len(v), len({x["acheteur"] for x in v}), flush=True)
    u = {}
    for r in v:
        u.setdefault(r["acheteur"], r)
    sel = list(u.values())
    ecrire("retours_bruts21.csv", sel)
    collecter(p / "bo", sorted([r[k] for r in sel for k in ("origine", "retour")]))
