"""Présenter les créneaux manquants de la campagne sans interpolation."""

from datetime import datetime, timezone, timedelta
from pathlib import Path
import sys, json, csv
from scripts.irve23 import parc, URL
from scripts.continuite23 import analyser

DEBUT = datetime(2026, 12, 30, 18, tzinfo=timezone.utc)


def lire_heures(p, fin):
    for i in range(720):
        h = DEBUT + timedelta(hours=i)
        if h >= fin:
            break
        f = p / h.strftime("%Y-%m-%d/%H.jsonl")
        if not f.exists():
            if h + timedelta(hours=1) <= fin:
                yield dict(fin=h.isoformat(), source=URL, erreur="créneau absent")
            continue
        x = json.loads(f.read_text(encoding="utf8"))
        d = datetime.fromisoformat(x["fin"])
        if not h <= d < h + timedelta(hours=1) or d > fin:
            raise ValueError(f)
        yield x


if __name__ == "__main__":
    ids = parc(Path("demande/etats22.csv"))
    writer = None
    for row in analyser(
        ids, lire_heures(Path(sys.argv[1]), datetime.now(timezone.utc)), 5400
    ):
        if writer is None:
            writer = csv.DictWriter(sys.stdout, fieldnames=row.keys(), delimiter=";")
            writer.writeheader()
        writer.writerow(row)
