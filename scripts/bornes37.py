"""Temps minimal de service sous hypothèses explicites, avril et mai 2017."""

import csv, sys, gzip, json
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime
from scripts.echantillons import ecrire
from fractions import Fraction

A, B = [
    int(datetime.fromisoformat("2017-" + m + "-01T00:00:00+02:00").timestamp())
    for m in ["04", "06"]
]


def conflits(groupes):
    rejet = set()
    for lignes in groupes.values():
        fin = -1
        for a, b, i in sorted(lignes):
            if a < fin:
                rejet.update([i, precedent])
            if b > fin:
                fin, precedent = b, i
    return rejet


def plancher(secondes, k, n):
    return sum(sorted(secondes, reverse=True)[k:], Fraction()) / (n * (B - A))


def calcul(d):
    with gzip.open(d / "profils.gz", "rt") as f:
        profils = list(map(json.loads, f))
    m = dict(profils)
    if len(m) != len(profils):
        raise ValueError("Profil en double")
    zones = {
        r[0].split("*")[4]: r[1]
        for r in list(csv.reader((d / "chargeAreas.csv").open()))[1:]
    }
    tx = Counter(
        (p.rsplit("-", 1)[0], int(a), int(b), int(w))
        for p, _, a, b, w in csv.reader((d / "transactions.csv").open())
    )
    sessions = list(csv.reader((d / "sessions.csv").open()))
    groupes = defaultdict(list)
    cle = defaultdict(list)
    for i, p, prise, a, b, _ in sessions:
        groupes[p].append((int(a), int(b), i))
        cle[p, prise, a, b].append(i)
    doublons = {i for ids in cle.values() if len(ids) > 1 for i in ids}
    chevauche = conflits(groupes)

    def controle():
        for i, p, prise, a, b, motif in sessions:
            a, b = int(a), int(b)
            v = m.get(i)
            if i in doublons:
                yield "doublon", None
                continue
            if i in chevauche:
                yield "intersection", None
                continue
            if not A <= a < b <= B:
                yield "fenêtre", None
                continue
            if not v:
                yield "profil absent", None
                continue
            if motif in ("Power Outage", "Start Error"):
                yield "incident", None
                continue
            z, _, j = p.split("*")[4:7]
            w = v[-1][2]
            if w <= 0:
                yield "sans énergie", None
                continue
            if tx[zones[z], a, b, w] != 1:
                yield "transaction non unique ou absente", None
                continue
            fin = a
            wh = 0
            retards = []
            for t, duree, val, date in v:
                if t != fin or duree <= 0 or val < wh:
                    break
                fin = t + duree
                wh = val
                retards.append(datetime.fromisoformat(date).timestamp() - fin)
            if len(retards) != len(v) or fin != b:
                yield "chronologie ou cumul", None
                continue
            if min(retards) < 0:
                yield "horloge", None
                continue
            kw = 3 if j == "2" else 22
            s = Fraction(w * 18, 5 * kw)
            if s > b - a:
                yield "puissance moyenne", None
                continue
            # Sensibilité à un compteur dont le premier index serait antérieur à la session.
            increments = [(r[2] - l[2], r[1]) for l, r in zip(v, v[1:])]
            robuste = (
                w - v[0][2] if all(dw * 18 <= 110 * dt for dw, dt in increments) else 0
            )
            yield "admis", (max(retards), s, p, w, robuste)

    obs = list(controle())
    ecrire(
        "exclusions37.csv",
        [
            dict(motif=k, sessions=v)
            for k, v in sorted(Counter(k for k, _ in obs).items())
        ],
    )
    out = []
    for delai in [60, 300, 3600, 86400, None]:
        rows = [r for _, r in obs if r and (delai is None or r[0] <= delai)]
        for k in (0, 1, 10, 100):
            for kw in ["par position", "22 partout", "22 hors premier index"]:
                s = [
                    (
                        v
                        if kw == "par position"
                        else Fraction((w if kw == "22 partout" else robuste) * 18, 110)
                    )
                    for _, v, p, w, robuste in rows
                ]
                retenus = [r for r, t in zip(rows, s) if t > 0]
                low = plancher(s, k, len(groupes))
                out.append(
                    dict(
                        delai_s=delai or "libre",
                        plafond=kw,
                        erreurs_max=k,
                        points_cohorte=len(groupes),
                        points_contributeurs=len(set(r[2] for r in retenus)),
                        sessions=len(retenus),
                        wh=sum(
                            r[4 if kw == "22 hors premier index" else 3]
                            for r in retenus
                        ),
                        minimum_pct=round(float(100 * low), 7),
                        maximum_pct=100,
                    )
                )
    ecrire("service37.csv", out)
    print(
        len(m),
        len(set(m) - {r[0] for r in sessions}),
        len(doublons),
        len(chevauche),
        len(groupes),
    )


if __name__ == "__main__":
    calcul(Path(sys.argv[1]) / "irve")
