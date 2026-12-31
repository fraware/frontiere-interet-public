"""Ne relier que deux coupes consécutives exploitables de la même cohorte."""

from scripts.irve23 import parc, URL
from scripts.echantillons import ecrire
from pathlib import Path
from collections import Counter
import json, sys, hashlib
from datetime import datetime


def analyser(ids, rows, max_s):
    h = hashlib.sha256("\n".join(ids).encode()).hexdigest()
    last = None
    before = None
    for x in rows:
        d = datetime.fromisoformat(x["fin"])
        if last and d <= last:
            raise ValueError("chronologie")
        if x["source"] != URL:
            raise ValueError("source")
        if "erreur" in x:
            yield dict(
                fin=x["fin"],
                reseau="tous",
                lecture=(
                    "créneau absent"
                    if x["erreur"] == "créneau absent"
                    else "collecte en échec"
                ),
                parc="",
                absents="",
                anciens="",
                inconnus="",
                service="",
                hors_service="",
                sorties="",
                retours="",
            )
            before = None
            last = d
            continue
        t = x["etats"]
        if x["parc"] != h or len(t) != len(ids) or set(t) - set("SHIshiX-"):
            raise ValueError("coupe invalide")
        compare = before is not None and (d - last).total_seconds() <= max_s
        for r in sorted(set(k[:5] for k in ids)):
            indices = [i for i, k in enumerate(ids) if k.startswith(r)]
            c = Counter(t[i] for i in indices)
            diff = Counter(before[i] + t[i] for i in indices) if compare else Counter()
            yield dict(
                fin=x["fin"],
                reseau=r,
                lecture=(
                    "aucun message récent"
                    if not c["S"] + c["H"] + c["I"]
                    else "flux observé"
                ),
                parc=len(indices),
                absents=c["-"],
                anciens=sum(c[a] for a in "shi"),
                inconnus=c["X"] + c["I"],
                service=c["S"],
                hors_service=c["H"],
                sorties=diff["SH"] if compare else "",
                retours=diff["HS"] if compare else "",
            )
        last = d
        before = t


if __name__ == "__main__":
    t = list(map(json.loads, Path("demande/releves23.jsonl").read_text().splitlines()))
    ecrire(
        "continuite23.csv", list(analyser(parc(Path("demande/etats22.csv")), t, 120))
    )
