"""Conserver un état par point puis seulement les changements de message, en UTC."""

from pathlib import Path
import sys, csv, hashlib, subprocess
from datetime import datetime, timezone
from collections import Counter
from scripts.echantillons import lire, ecrire

URL = "https://proxy.transport.data.gouv.fr/resource/consolidation-nationale-irve-dynamique"


def produire(files):
    ids = {x["point"] for x in lire("points20.csv")}
    old = {}
    journal = []
    synth = []
    for f in files:
        if not f.exists():
            subprocess.run(
                ["curl", "-fsSL", "--max-time", "120", URL, "-o", str(f)], check=True
            )
        c = Counter()
        vus = set()
        with f.open(encoding="utf-8-sig") as file:
            for x in csv.DictReader(file):
                k = x["id_pdc_itinerance"]
                if k not in ids:
                    continue
                if k in vus:
                    raise ValueError(k)
                vus.add(k)
                t = datetime.fromisoformat(x["horodatage"])
                if t.tzinfo is None:
                    raise ValueError(k)
                t = t.astimezone(timezone.utc).isoformat()
                obs = t, x["etat_pdc"], x["occupation_pdc"]
                c[obs[1]] += 1
                if k in old:
                    if obs == old[k]:
                        continue
                    if t <= old[k][0]:
                        c["anomalies"] += 1
                    elif obs[1] != old[k][1]:
                        c["changements"] += 1
                journal.append(
                    dict(
                        releve=f.name,
                        point=k,
                        horodatage_utc=t,
                        etat=obs[1],
                        occupation=obs[2],
                    )
                )
                old[k] = obs
        synth.append(
            dict(
                releve=f.name,
                fin_lecture_utc=datetime.fromtimestamp(
                    f.stat().st_mtime, timezone.utc
                ).isoformat(),
                sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                source=URL,
                observes=len(vus),
                absents=len(ids - vus),
                en_service=c["en_service"],
                hors_service=c["hors_service"],
                autres=len(vus) - c["en_service"] - c["hors_service"],
                changements=c["changements"],
                anomalies=c["anomalies"],
            )
        )
    return synth, journal


if __name__ == "__main__":
    t, j = produire(list(map(Path, sys.argv[1:])))
    ecrire("charge21.csv", t)
    ecrire("etats21.csv", j)
