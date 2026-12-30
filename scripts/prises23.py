"""Confronter les bascules publiées aux états des prises et aux horodatages du même flux."""

from scripts.irve23 import parc, instant
from scripts.echantillons import ecrire
from pathlib import Path
import csv, io, json, sys
from datetime import datetime


def produire(p):
    ids = parc(Path("demande/etats22.csv"))
    rows = list(
        map(json.loads, Path("demande/releves23.jsonl").read_text().splitlines())
    )
    previous = None
    for m, x in zip(map(json.loads, (p / "releves.jsonl").open()), rows, strict=True):
        if x["fin"] != m["fin"]:
            raise ValueError(m)
        if "erreur" in x:
            previous = None
            continue
        b = (p / m["fichier"]).read_bytes()
        fin = datetime.fromisoformat(x["fin"])
        if instant(ids, b, fin) != x:
            raise ValueError(m)
        points = set(ids)
        data = {
            r["id_pdc_itinerance"]: r
            for r in csv.DictReader(io.StringIO(b.decode("utf-8-sig")))
            if r["id_pdc_itinerance"] in points
        }
        if previous is not None and (fin - avant).total_seconds() <= 120:
            for k, a, z in zip(ids, previous, x["etats"], strict=True):
                if a + z not in ("SH", "HS"):
                    continue
                l, r = last[k], data[k]

                def prises(row):
                    return " | ".join(
                        k[11:] + "=" + v
                        for k, v in row.items()
                        if k.startswith("etat_prise_") and v
                    )

                yield dict(
                    point=k,
                    transition=a + z,
                    coupe_avant=avant.isoformat(),
                    coupe_apres=x["fin"],
                    message_avant=l["horodatage"],
                    message_apres=r["horodatage"],
                    horloge_avance=int(
                        datetime.fromisoformat(l["horodatage"])
                        < datetime.fromisoformat(r["horodatage"])
                    ),
                    avant=prises(l),
                    apres=prises(r),
                    occupation_avant=l["occupation_pdc"],
                    occupation_apres=r["occupation_pdc"],
                    cause_physique="non établie",
                )
        previous = x["etats"]
        avant = fin
        last = data


if __name__ == "__main__":
    ecrire("prises23.csv", list(produire(Path(sys.argv[1]))))
