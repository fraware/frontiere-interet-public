"""Diagnostic rétrospectif sur le périmètre exact du cycle 26, sans réviser le gel."""

from datetime import date, timedelta
from pathlib import Path
from statistics import mean
import json, sys
from scripts.echantillons import lire, ecrire
from scripts.fonctions26 import acheteur

METHODES = (
    "nul",
    "global26",
    "groupe26",
    "frequence",
    "jeffreys",
    "rare1",
    "rare2",
    "partiel",
)


def predictions(path):
    t = lire("base26.csv")
    ids = {x["avis"] for x in t}
    cles = {
        x["id"]: acheteur(x["acheteur"])
        for x in map(json.loads, path.open())
        if x["id"] in ids
    }
    annexe = {x["avis"]: x for x in lire("chronologie26.csv")}
    for x in t:
        debut = date.fromisoformat(x["centre"]) - timedelta(days=90)
        if date.fromisoformat(x["publication"]) >= debut:
            continue
        avant = [
            a
            for a in t
            if date.fromisoformat(a["centre"]) + timedelta(days=120) < debut
            and cles[x["avis"]] != cles[a["avis"]]
        ]
        g = [a for a in avant if a["groupe"] == x["groupe"]]
        if not g:
            continue
        n, k = len(avant), sum(int(a["observe"]) for a in avant)
        m, j = len(g), sum(int(a["observe"]) for a in g)
        ref = annexe.pop(x["avis"])
        p = round((k + 1) / (n + 2), 8)
        q = round((j + 1) / (m + 2), 8)
        if (p, q, n, m, x["observe"], debut.isoformat()) != (
            float(ref["reference"]),
            float(ref["probabilite"]),
            int(ref["apprentissage"]),
            int(ref["groupe"]),
            ref["observe"],
            ref["ouverture"],
        ):
            raise ValueError(x["avis"])
        yield dict(
            avis=x["avis"],
            ouverture=debut.isoformat(),
            n=n,
            positifs=k,
            n_groupe=m,
            positifs_groupe=j,
            y=int(x["observe"]),
            nul=0,
            global26=p,
            groupe26=q,
            frequence=k / n,
            jeffreys=(k + 0.5) / (n + 1),
            rare1=(k + 1) / (n + 100),
            rare2=(k + 2) / (n + 100),
            partiel=(j + 50 * p) / (m + 50),
        )
    if annexe:
        raise ValueError("périmètre modifié")


def scores(t):
    for periode in ["ensemble", "moins de 100", "100 ou plus"] + sorted(
        set(x["ouverture"][:4] for x in t)
    ):
        v = [
            x
            for x in t
            if periode == "ensemble"
            or x["ouverture"].startswith(periode)
            or periode == "moins de 100"
            and x["n"] < 100
            or periode == "100 ou plus"
            and x["n"] >= 100
        ]
        if not v:
            continue
        for k in METHODES:
            b = mean((float(x[k]) - int(x["y"])) ** 2 for x in v)
            y = sum(int(x["y"]) for x in v)
            yield dict(
                periode=periode,
                methode=k,
                n=len(v),
                observes=y,
                attendus=round(sum(float(x[k]) for x in v), 6),
                brier=round(b, 10),
                ecart_nul=round(b - y / len(v), 10),
            )


if __name__ == "__main__":
    t = list(predictions(Path(sys.argv[1])))
    ecrire("rares27.csv", t)
    ecrire("scores27.csv", list(scores(t)))
