"""Restituer les états publiés et les transitions encadrées par deux observations consécutives."""

import csv, hashlib, json, sys
from datetime import datetime
from pathlib import Path
from collections import Counter
from scripts.echantillons import ecrire, lire
from scripts.collecte22 import URL

STATIQUE = "https://proxy.transport.data.gouv.fr/resource/consolidation-transport-irve-statique"
RESEAUX = {
    "FRS14": "200045938",
    "FRS77": "200041309",
    "FRS49": "254901309",
    "FRY03": "257825646",
    "FRBFC": "200047181",
    "FRSIP": "257500041",
}


def sha(f):
    with f.open("rb") as h:
        return hashlib.file_digest(h, "sha256").hexdigest()


def parc(f):
    ids = {}
    sources = {}
    with f.open(encoding="utf-8-sig") as file:
        for x in csv.DictReader(file):
            k = x["id_pdc_itinerance"]
            r = k[:5]
            if r not in RESEAUX or x["siren_amenageur"] != RESEAUX[r]:
                continue
            if k in ids:
                raise ValueError(k)
            ids[k] = r
            sources[r, x["nom_amenageur"], x["nom_operateur"]] = (
                sources.get((r, x["nom_amenageur"], x["nom_operateur"]), 0) + 1
            )
    h = sha(f)
    ecrire(
        "parcs22.csv",
        [
            dict(
                reseau=r,
                siren=RESEAUX[r],
                amenageur=a,
                operateur=b,
                n=n,
                source=STATIQUE,
                sha256=h,
            )
            for (r, a, b), n in sorted(sources.items())
        ],
    )
    return ids


def traiter(p):
    ids = parc(p / "static")
    old = {}
    journal = []
    synth = []
    sources = []
    precedente = None
    assert {k for k in ids if k.startswith("FRS14")} == {
        x["point"] for x in lire("points20.csv")
    }
    for i, line in enumerate((p / "irve/releves.jsonl").read_text().splitlines(), 1):
        src = json.loads(line)
        fin = datetime.fromisoformat(src["fin"])
        if precedente and not 0 < (fin - precedente).total_seconds() <= 120:
            old = {}
        precedente = fin
        f = p / "irve" / src["fichier"]
        sources.append(dict(i=i, **src, url=URL))
        if not src["sha256"]:
            old = {}
            continue
        if sha(f) != src["sha256"]:
            raise ValueError(f)
        now = {}
        compteurs = {r: Counter() for r in RESEAUX}
        with f.open(encoding="utf-8-sig") as file:
            for x in csv.DictReader(file):
                k = x["id_pdc_itinerance"]
                if k not in ids:
                    continue
                if k in now:
                    raise ValueError(k)
                now[k] = (x["etat_pdc"], x["occupation_pdc"], x["horodatage"])
        for k, r in sorted(ids.items()):
            c = compteurs[r]
            a = old.get(k)
            b = now.get(k, ("absent", "", ""))
            c[b[0]] += 1
            t = datetime.fromisoformat(b[2]) if b[2] else None
            if t:
                age = (fin - t).total_seconds()
                if age < 0:
                    c["futur"] += 1
                if age > 86400:
                    c["ancien"] += 1
            if a == b:
                continue
            journal.append(dict(i=i, point=k, etat=b[0], occupation=b[1], message=b[2]))
            if a and a[2] and t:
                if t <= datetime.fromisoformat(a[2]) or t > fin:
                    c["anomalie"] += 1
                elif (a[0], b[0]) == ("en_service", "hors_service"):
                    c["sorties"] += 1
                elif (a[0], b[0]) == ("hors_service", "en_service"):
                    c["retours"] += 1
        for r, c in compteurs.items():
            n = sum(v == r for v in ids.values())
            synth.append(
                dict(
                    i=i,
                    fin=src["fin"],
                    reseau=r,
                    parc=n,
                    absent=c["absent"],
                    en_service=c["en_service"],
                    hors_service=c["hors_service"],
                    autre=n - c["absent"] - c["en_service"] - c["hors_service"],
                    plus_24h=c["ancien"],
                    futur=c["futur"],
                    sorties=c["sorties"],
                    retours=c["retours"],
                    horloge_incoherente=c["anomalie"],
                )
            )
        old = {k: now.get(k, ("absent", "", "")) for k in ids}
    ecrire("releves22.csv", sources)
    ecrire("etats22.csv", journal)
    ecrire("disponibilite22.csv", synth)


if __name__ == "__main__":
    traiter(Path(sys.argv[1]))
