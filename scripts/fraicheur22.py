"""Rejeu complet de la table différentielle, y compris les points manquants."""

from datetime import datetime
import csv, sys
from pathlib import Path
from collections import defaultdict, Counter
from scripts.echantillons import lire, ecrire


def rejouer(cache=None):
    groupes = defaultdict(list)
    courant = {}
    for x in lire("etats22.csv"):
        groupes[x["i"]].append(x)
    parcs = defaultdict(int)
    for x in lire("parcs22.csv"):
        parcs[x["reseau"]] += int(x["n"])
    stats = {(x["i"], x["reseau"]): x for x in lire("disponibilite22.csv")}
    for s in lire("releves22.csv"):
        if not s["sha256"]:
            courant.clear()
            continue
        i = s["i"]
        fin = datetime.fromisoformat(s["fin"])
        for x in groupes[i]:
            courant[x["point"]] = (x["etat"], x["occupation"], x["message"])
        if cache:
            with (cache / "irve" / s["fichier"]).open(encoding="utf-8-sig") as f:
                brut = {x[0]: tuple(x[1:4]) for x in csv.reader(f) if x[0] in courant}
            assert brut == {k: v for k, v in courant.items() if v[0] != "absent"}
        freq = defaultdict(Counter)
        for point, (etat, occupation, t) in courant.items():
            r = point[:5]
            freq[r][etat] += 1
            if not t:
                continue
            age = (fin - datetime.fromisoformat(t)).total_seconds()
            for minutes in (5, 60, 1440):
                if 0 <= age <= minutes * 60:
                    freq[r, minutes][etat] += 1
        for r, n in sorted(parcs.items()):
            assert sum(freq[r].values()) == n
            for k in ("en_service", "hors_service", "absent"):
                assert freq[r][k] == int(stats[i, r][k])
            for minutes in (5, 60, 1440):
                c = freq[r, minutes]
                ok = c["en_service"]
                hs = c["hors_service"]
                yield dict(
                    i=i,
                    reseau=r,
                    minutes=minutes,
                    parc=n,
                    recents=sum(c.values()),
                    en_service=ok,
                    hors_service=hs,
                    indetermines=n - ok - hs,
                    borne_basse=round(ok / n, 6),
                    borne_haute=round(1 - hs / n, 6),
                )


if __name__ == "__main__":
    ecrire(
        "fraicheur22.csv",
        list(rejouer(Path(sys.argv[1]) if len(sys.argv) > 1 else None)),
    )
