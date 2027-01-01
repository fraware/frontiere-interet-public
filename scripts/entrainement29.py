"""Refaire les huit estimations chronologiques en supprimant un bloc à la fois."""

from collections import Counter
from datetime import date, timedelta
from pathlib import Path
import sys, json
from scripts.echantillons import lire, ecrire
from scripts.rares27 import METHODES
from scripts.fonctions26 import acheteur


def regles(n, k, m, j):
    if not (0 <= j <= m <= n and 0 <= k - j <= n - m):
        raise ValueError("comptages")
    if not m:
        return None
    p = round((k + 1) / (n + 2), 8)
    return (
        0,
        p,
        round((j + 1) / (m + 2), 8),
        k / n,
        (k + 0.5) / (n + 1),
        (k + 1) / (n + 100),
        (k + 2) / (n + 100),
        (j + 50 * p) / (m + 50),
    )


def construire(p):
    t = lire("base26.csv")
    ids = {a["avis"] for a in t}
    cles = {
        x["id"]: acheteur(x["acheteur"])
        for x in map(json.loads, p.open())
        if x["id"] in ids
    }
    if set(cles) != ids or not all(cles.values()):
        raise ValueError("identités")
    for x in t:
        x["cle"] = cles[x["avis"]]
        x["ouverture"] = date.fromisoformat(x["centre"]) - timedelta(days=90)
        x["annee"] = str(x["ouverture"].year)
        x["y"] = int(x["observe"])
    return t


def evaluer(t):
    ref = {a["avis"]: a for a in lire("rares27.csv")}
    tests = []
    for x in t:
        if x["avis"] not in ref:
            continue
        avant = [
            a
            for a in t
            if a["ouverture"] + timedelta(days=210) < x["ouverture"]
            and a["cle"] != x["cle"]
        ]
        compte = Counter()
        for a in avant:
            for k in (None, ("cle", a["cle"]), ("annee", a["annee"])):
                compte[k, 0] += 1
                compte[k, 1] += a["y"]
                if x["groupe"] == a["groupe"]:
                    compte[k, 2] += 1
                    compte[k, 3] += a["y"]
        val = regles(*(compte[None, i] for i in range(4)))
        r = ref[x["avis"]]
        if any(float(r[m]) != s for m, s in zip(METHODES, val, strict=True)) or x[
            "y"
        ] != int(r["y"]):
            raise ValueError(x["avis"])
        tests.append((x, compte))
    if len(tests) != len(ref):
        raise ValueError("échantillon")
    exclusions = [None] + [
        (k, v) for k in ("cle", "annee") for v in sorted(set(a[k] for a in t))
    ]
    for b in exclusions:
        nb = y = abst = changes = 0
        scores = [0.0] * 8
        fixes = [0.0] * 8
        for x, c in tests:
            if b and x[b[0]] == b[1]:
                continue
            val = regles(*(c[None, i] - (c[b, i] if b else 0) for i in range(4)))
            if val is None:
                abst += 1
                continue
            nb += 1
            y += x["y"]
            changes += int(bool(b and c[b, 0]))
            for i, z in enumerate(val):
                scores[i] += (z - x["y"]) ** 2
                fixes[i] += (float(ref[x["avis"]][METHODES[i]]) - x["y"]) ** 2
        if not nb:
            raise ValueError("aucune prédiction")
        for i, m in enumerate(METHODES):
            yield dict(
                exclusion=b[0] if b else "aucune",
                bloc=b[1] if b else "",
                methode=m,
                n=nb,
                positifs=y,
                abstentions=abst,
                historiques_modifies=changes,
                brier=round(scores[i] / nb, 10),
                delta_zero=round((scores[i] - y) / nb, 10),
                delta_fixe=round((scores[i] - fixes[i]) / nb, 10),
            )


if __name__ == "__main__":
    ecrire("retraits29.csv", list(evaluer(construire(Path(sys.argv[1])))))
