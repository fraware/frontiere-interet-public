"""Comparer les horodatages absolus et conserver les régressions éventuelles."""

from scripts.fraicheur25 import mesurer, resumer, URL
from scripts.echantillons import lire, ecrire
from pathlib import Path
from datetime import datetime, timedelta
from collections import Counter
import hashlib, sys, csv, io


def comparaison(t, fin):
    avant = datetime.fromisoformat(lire("age_source25.csv")[0]["instant"])
    if fin <= avant:
        raise ValueError("ordre des observations")
    for a, b in zip(lire("ages25.csv"), t, strict=True):
        if a["point"] != b["point"]:
            raise ValueError("identité")
        delta = ""
        if a["statut"] == b["statut"] == "daté":
            delta = (
                (fin - timedelta(seconds=float(b["age_secondes"])))
                - (avant - timedelta(seconds=float(a["age_secondes"])))
            ).total_seconds()
            statut = "avance" if delta > 0 else "recul" if delta < 0 else "identique"
        else:
            statut = "non comparable"
        yield dict(b, variation_s=delta, horodatage=statut)


def bilan(t):
    for x in resumer(t):
        k = x["reseau"]
        v = [b for b in t if k == "ensemble" or b["point"].startswith(k)]
        c = Counter(b["horodatage"] for b in v)
        yield dict(
            **x,
            avances=c["avance"],
            reculs=c["recul"],
            stables=c["identique"],
            non_comparables=c["non comparable"],
            avances_anciennes=sum(
                b["horodatage"] == "avance" and float(b["age_secondes"]) >= 3600
                for b in v
            ),
        )


if __name__ == "__main__":
    p = Path(sys.argv[1])
    b = (p / "age26").read_bytes()
    fin = datetime.fromisoformat((p / "age26.fin").read_text().strip())
    t = list(comparaison(mesurer(b, fin), fin))
    ecrire(
        "age_source26.csv",
        [
            dict(
                instant=fin.isoformat(),
                source=URL,
                sha256=hashlib.sha256(b).hexdigest(),
            )
        ],
    )
    ids = {x["point"] for x in t}
    v = sorted(
        [
            dict(
                point=x["id_pdc_itinerance"],
                horodatage=x["horodatage"],
                etat=x["etat_pdc"],
            )
            for x in csv.DictReader(io.StringIO(b.decode("utf-8-sig")))
            if x["id_pdc_itinerance"] in ids
        ],
        key=lambda x: x["point"],
    )
    ecrire("messages26.csv", v)
    ecrire("ages26.csv", t)
    ecrire("fraicheur26.csv", list(bilan(t)))
