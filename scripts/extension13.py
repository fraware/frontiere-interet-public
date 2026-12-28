"""Recherche rétrospective additionnelle. Conserver intacte la sélection de référence."""

from scripts.echantillons import lire, ecrire, journee, BASE
from scripts.suivi_sepia import normaliser
from scripts.collecte12 import collecter
from pathlib import Path
from datetime import date, timedelta
import re, sys, json


def completer():
    vus = {r["id"] for y in range(2023, 2026) for r in lire(f"notices{y}.csv")}
    out = []
    for n in range(1096):
        for r in journee(BASE, date(2023, 10, 1) + timedelta(days=n))[0]:
            if r["id"] in vus:
                continue
            o = normaliser(r["objet"] or "")
            if re.search(r"\brecharg(?:e|es|ement|ements)\b", o) and re.search(
                r"vehicule|electriqu|hybride|mobilite|automobile|voiture|autobus|\bbus\b",
                o,
            ):
                out.append(
                    dict(
                        id=r["id"],
                        date=r["date_parution"],
                        objet=r["objet"],
                        acheteur=r["acheteur"],
                        source=r["avis"],
                    )
                )
    return out


def qualifier(rows, rep):
    for r in rows:
        d = json.loads((rep / (r["id"] + ".json")).read_bytes())
        if (r["id"], r["date"], r["objet"]) != (
            d["idweb"],
            d["dateparution"],
            d["objet"],
        ):
            raise ValueError(r["id"])
        r.update(
            procedure=d["contractfolderid"] or "",
            nature=d["nature"],
            lecture=(
                "périmètre mixte à examiner"
                if re.search(
                    r"carburant|cartes? accreditiv|telepeage|peage|stations? service",
                    normaliser(r["objet"]),
                )
                else "à examiner"
            ),
        )
        if r["id"] in ["25-141748", "25-52575"]:
            if r["procedure"] != "40442424-056b-4c5b-bddc-3441a766b21a":
                raise ValueError(r)
            r["lecture"] = "Rouen, service de recharge confirmé"
    return rows


if __name__ == "__main__":
    rr = completer()
    rep = Path(sys.argv[1])
    collecter(rep, [r["id"] for r in rr])
    ecrire("extension13.csv", qualifier(rr, rep))
