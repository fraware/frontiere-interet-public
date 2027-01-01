"""Relevé public minimal. Aucune adresse de poste ni donnée d'identification."""

import csv, hashlib, io, json, subprocess
from datetime import datetime, timezone
from scripts.parcours24 import produire
from scripts.sonder29 import lecture

URL = "https://proxy.transport.data.gouv.fr/resource/qualicharge-irve-dynamique"


def heure():
    return datetime.now(timezone.utc).isoformat()


def synthese(b):
    h = {}
    for r in csv.DictReader(io.StringIO(b.decode("utf-8-sig"))):
        k = r["id_pdc_itinerance"][:5]
        if k not in ("FRS49", "FRS77", "FRY03", "FRSIP", "FRS95"):
            continue
        g = h.setdefault(k, {})
        i = r["id_pdc_itinerance"]
        if i in g:
            raise ValueError(i)
        g[i] = datetime.fromisoformat(r["horodatage"])
    if len(h) != 5:
        raise ValueError("périmètre")
    return {
        k: dict(
            n=len(v),
            dernier=max(v.values()).isoformat(),
            empreinte=hashlib.sha256(
                json.dumps(sorted((i, x.isoformat()) for i, x in v.items())).encode()
            ).hexdigest(),
        )
        for k, v in sorted(h.items())
    }


def collecter():
    t = [dict(x, fin=heure()) for x in produire(lecture)]
    debut = heure()
    b = subprocess.check_output(
        ["curl", "-fsSL", "--max-time", "60", "--max-filesize", "25000000", URL]
    )
    return dict(
        parcours=t,
        source=URL,
        debut=debut,
        fin=heure(),
        sha256=hashlib.sha256(b).hexdigest(),
        reseaux=synthese(b),
    )


if __name__ == "__main__":
    print(json.dumps(collecter(), ensure_ascii=False))
