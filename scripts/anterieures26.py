"""Relever uniquement une date explicitement remplacée dans le premier rectificatif connu."""

from scripts.echantillons import lire, ecrire
from pathlib import Path
from datetime import datetime, date
import hashlib, json, re, sys


def produire(p):
    t = lire("rectificatifs25.csv")
    archives = {x["avis"]: x for x in lire("archives25.csv")}
    for x in t:
        if (
            sum(
                y["origine"] == x["origine"] and y["publication"] <= x["publication"]
                for y in t
            )
            != 1
        ):
            continue
        k = x["avis"]
        b = (p / "lies" / (k + ".json")).read_bytes()
        if hashlib.sha256(b).hexdigest() != x["sha256"]:
            raise ValueError(k)
        s = json.loads(json.loads(b)["donnees"])["RENSEIGNEMENTS_COMPLEMENTAIRES"][
            "RENS_COMPLEMENT"
        ]
        m = re.search(
            r"Date et heure limites? de réception des plis, Au lieu de (\d\d/\d\d/2022) à \d\dh\d\d, lire (\d\d/\d\d/2022) à \d\dh\d\d",
            s,
            re.I,
        )
        if not m:
            continue
        a, z = [datetime.strptime(v, "%d/%m/%Y").date() for v in m.groups()]
        if z.isoformat() != x["revision"]:
            raise ValueError(k)
        yield dict(
            origine=x["origine"],
            avis=k,
            publication=x["publication"],
            remplacee=a,
            nouvelle=z,
            ecart_j=(z - a).days,
            passage=m[0],
            source=archives[k]["source"],
            empreinte_xml=archives[k]["sha256"],
        )


if __name__ == "__main__":
    ecrire("anterieures26.csv", list(produire(Path(sys.argv[1]))))
