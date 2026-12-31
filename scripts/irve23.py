"""Conserver une coupe compacte des points du cycle 22, sans imputer les heures absentes."""

import csv, hashlib, io, json, sys, subprocess
from datetime import datetime, timezone
from pathlib import Path

URL = "https://proxy.transport.data.gouv.fr/resource/consolidation-nationale-irve-dynamique"


def parc(f):
    with f.open(encoding="utf-8-sig") as h:
        ids = sorted(
            x["point"] for x in csv.DictReader(h, delimiter=";") if x["i"] == "1"
        )
    if len(set(ids)) != 5179 or len(ids) != 5179:
        raise ValueError("parc incomplet")
    return ids


def encoder(ids, b, fin, details=None):
    observations = {}
    points = set(ids)
    for x in csv.DictReader(io.StringIO(b.decode("utf-8-sig"))):
        k = x["id_pdc_itinerance"]
        if k not in points:
            continue
        if k in observations:
            raise ValueError("point répété")
        t = datetime.fromisoformat(x["horodatage"]) if x["horodatage"] else None
        age = (fin - t).total_seconds() if t else -1
        etat = {"en_service": "S", "hors_service": "H"}.get(x["etat_pdc"], "I")
        if details is not None:
            etats = {
                v for key, v in x.items() if key and key.startswith("etat_prise_") and v
            }
            prise = (
                "-"
                if not etats
                else (
                    "F"
                    if etats == {"fonctionnel"}
                    else (
                        "H"
                        if etats == {"hors_service"}
                        else "M" if {"fonctionnel", "hors_service"} <= etats else "?"
                    )
                )
            )
            details[k] = (
                prise,
                "1" if 0 <= age < 3600 else "0" if age >= 3600 else "?",
            )
        observations[k] = "X" if age < 0 else etat.lower() if age > 86400 else etat
    if not observations:
        raise ValueError("aucune observation")
    return "".join(observations.get(k, "-") for k in ids)


def instant(ids, b, fin, *, enrichir=False):
    details = {} if enrichir else None
    coupe = dict(
        fin=fin.isoformat(),
        parc=hashlib.sha256("\n".join(ids).encode()).hexdigest(),
        source=URL,
        sha256=hashlib.sha256(b).hexdigest(),
        etats=encoder(ids, b, fin, details),
    )
    if enrichir:
        coupe["prises"] = "".join(details.get(k, "--")[0] for k in ids)
        coupe["moins_une_heure"] = "".join(details.get(k, "--")[1] for k in ids)
    return coupe


def capturer(ids):
    q = subprocess.run(["curl", "-fsSL", "--max-time", "55", URL], capture_output=True)
    t = datetime.now(timezone.utc)
    if q.returncode:
        return dict(fin=t.isoformat(), source=URL, erreur=q.returncode)
    try:
        return instant(ids, q.stdout, t, enrichir=True)
    except (ValueError, TypeError, KeyError) as e:
        return dict(fin=t.isoformat(), source=URL, erreur=type(e).__name__)


def archiver(p, ids):
    for s in map(json.loads, (p / "releves.jsonl").open()):
        if not s["sha256"]:
            yield dict(fin=s["fin"], source=URL, erreur=s["code"] or "format")
            continue
        b = (p / s["fichier"]).read_bytes()
        if hashlib.sha256(b).hexdigest() != s["sha256"]:
            raise ValueError(s)
        yield instant(ids, b, datetime.fromisoformat(s["fin"]))


if __name__ == "__main__":
    ids = parc(Path("demande/etats22.csv"))
    if len(sys.argv) == 1:
        print(json.dumps(capturer(ids), separators=(",", ":")))
    else:
        for x in archiver(Path(sys.argv[1]), ids):
            print(json.dumps(x, separators=(",", ":")))
