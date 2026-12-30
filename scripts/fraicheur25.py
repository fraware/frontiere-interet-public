"""Mesurer l'ancienneté déclarée, même lorsque la campagne est discontinue."""

import csv, hashlib, io, sys, subprocess
from datetime import datetime, timezone
from pathlib import Path
from scripts.irve23 import URL, parc
from scripts.echantillons import ecrire


def mesurer(b, fin):
    ids = parc(Path("demande/etats22.csv"))
    suivi = set(ids)
    vus = {}
    for x in csv.DictReader(io.StringIO(b.decode("utf-8-sig"))):
        k = x["id_pdc_itinerance"]
        if k not in suivi:
            continue
        if k in vus:
            raise ValueError(k)
        age = (
            (fin - datetime.fromisoformat(x["horodatage"])).total_seconds()
            if x["horodatage"]
            else -1
        )
        vus[k] = age if age >= 0 else None
    if not vus:
        raise ValueError("flux sans correspondance")
    for k in ids:
        yield dict(
            point=k,
            age_secondes=vus.get(k) if vus.get(k) is not None else "",
            statut=(
                "absent" if k not in vus else "invalide" if vus[k] is None else "daté"
            ),
        )


def resumer(t):
    for r in sorted({x["point"][:5] for x in t}) + ["ensemble"]:
        v = [x for x in t if r == "ensemble" or x["point"].startswith(r)]
        a = [float(x["age_secondes"]) for x in v if x["statut"] == "daté"]
        yield dict(
            reseau=r,
            parc=len(v),
            absents=sum(x["statut"] == "absent" for x in v),
            invalides=sum(x["statut"] == "invalide" for x in v),
            **{
                f"au_moins_{h}h": sum(s >= 3600 * h for s in a)
                for h in (1, 6, 12, 24, 72)
            },
        )


if __name__ == "__main__":
    p = Path(sys.argv[1])
    b = subprocess.check_output(["curl", "-fsSL", "--max-time", "60", URL])
    fin = datetime.now(timezone.utc)
    p.write_bytes(b)
    t = list(mesurer(b, fin))
    ecrire(
        "age_source25.csv",
        [
            dict(
                instant=fin.isoformat(),
                source=URL,
                sha256=hashlib.sha256(b).hexdigest(),
            )
        ],
    )
    ecrire("ages25.csv", t)
    ecrire("fraicheur25.csv", list(resumer(t)))
