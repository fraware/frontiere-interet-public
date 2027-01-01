"""Contrôle nécessaire par puissance moyenne, durée de connexion entière."""

from scripts.echantillons import ecrire
from collections import defaultdict
from datetime import datetime
import csv, gzip, sys
from pathlib import Path


def puissance(rows):
    groupes = defaultdict(set)
    for n, p, c, a, b, s, w, _, _ in rows:
        if not all((p, c, a, b, s, w)):
            continue
        t = (datetime.fromisoformat(b) - datetime.fromisoformat(a)).total_seconds()
        if t > 0 and abs(t - float(s)) <= 1 and int(w) > 0:
            groupes[n, p, c].add((a, b, int(w), int(t)))
    resultats = defaultdict(list)
    for (n, p, c), v in groupes.items():
        t = sorted(v)
        for i, (a, b, w, s) in enumerate(t):
            if any(u < b and a < v for j, (u, v, _, _) in enumerate(t) if i != j):
                continue
            resultats[n].append((p, c, w, s))
    for n, m in [("Bélib", 22), ("SAP travail", 150)]:
        for marge in (0, 5, 10):
            a = resultats[n]
            val = [(p, c, w) for p, c, w, s in a if 360 * w <= m * (100 + marge) * s]
            yield dict(
                reseau=n,
                plafond_kw=m,
                marge_pct=marge,
                sessions=len(a),
                au_dessus=len(a) - len(val),
                retenues=len(val),
                prises=len({(p, c) for p, c, _ in val}),
                wh=sum(w for _, _, w in val),
                maximum_kw=round(max(3.6 * w / s for _, _, w, s in a), 3),
            )


if __name__ == "__main__":
    with gzip.open(Path(sys.argv[1]) / "transactions.csv.gz", "rt") as f:
        it = csv.reader(f)
        next(it)
        ecrire("puissance36.csv", list(puissance(it)))
