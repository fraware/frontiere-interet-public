"""Comparer les cycles SDEC par fonction et conserver la granularité du point de charge."""

from scripts.identites17 import charger, lire, ecrire
from pathlib import Path
from datetime import date
import csv, hashlib, sys

URL = "https://static.data.gouv.fr/resources/bornes-de-recharge-pour-vehicules-electriques-mobisdec/3a84cede-2dae-4313-9b0d-13b097e3fc4a/20261222-144113/irve-statique-frs14-2026-12-22.csv"


def produire(bo, p):
    avis = charger(
        bo,
        "21-54729 21-105489 23-67128 23-105785 24-13165 24-62652 25-33472 25-74247 25-124204 26-19514".split(),
    )
    sources = []
    for i, d in sorted(avis.items()):
        if "FRD11" not in d["donnees"] and "calvados" not in d["donnees"].lower():
            raise ValueError(i)
        sources.append(
            dict(
                avis=i,
                publication=d["dateparution"],
                source="https://www.boamp.fr/pages/avis/?q=idweb:" + i,
                sha256=d["empreinte"],
            )
        )
    for a, b, key in [
        ("21-54729", "21-105489", "2021-Mdao0013"),
        ("23-67128", "23-105785", "2023-Mdao0015"),
        ("24-13165", "24-62652", "d421106d-a9f7-4888-8bb2-f3b1f3fd0ff1"),
        ("25-124204", "26-19514", "9d8821b1-ca61-496b-bb60-fbbce2e55464"),
        ("25-33472", "25-74247", "ebed2738-356b-4fd1-9e05-ec6c138e94d7"),
    ]:
        for i in [a, b]:
            if key not in avis[i]["donnees"]:
                raise ValueError(i)
    ecrire("sources20.csv", sources)
    t = []
    for f, ancien, lot, nouveau, lot2, annees in [
        (
            "exploitation et maintenance",
            "21-105489",
            "unique",
            "25-33472",
            "unique",
            range(2023, 2027),
        ),
        ("7 kVA AC", "24-62652", "1", "25-124204", "1", [2025, 2026]),
        (
            "20 à 30 kVA DC et 22 kVA AC",
            "24-62652",
            "3",
            "25-124204",
            "2",
            [2025, 2026],
        ),
    ]:
        for k, y in enumerate(annees):
            borne = date(y, 1, 1)
            pub = date.fromisoformat(avis[nouveau]["dateparution"])
            avance = (borne - pub).days
            t.append(
                dict(
                    zone="FRD11",
                    fonction=f,
                    attribution=ancien,
                    lot=lot,
                    options_exercees_hypothese=k,
                    fin_exclue=borne,
                    consultation=nouveau,
                    lot_suivant=lot2,
                    publication=pub,
                    avance_jours=avance,
                    dans_180_jours=int(0 < avance <= 180),
                )
            )
    ecrire("echeances20.csv", t)
    if (
        hashlib.sha256(p.read_bytes()).hexdigest()
        != "6a15f2d284656f5af3f01afad28c3366610c74b20f9575e2a8bf821e3b9acb24"
    ):
        raise ValueError(URL)
    points = []
    with p.open(encoding="utf-8-sig") as file:
        for x in csv.DictReader(file):
            if (
                x["nom_operateur"] != "Load Stations"
                or x["siren_amenageur"] != "200045938"
            ):
                raise ValueError(x["id_pdc_itinerance"])
            points.append(
                dict(
                    point=x["id_pdc_itinerance"],
                    station=x["id_station_itinerance"],
                    insee=x["code_insee_commune"],
                    kw=x["puissance_nominale"],
                    mise_en_service=x["date_mise_en_service"],
                    maj=x["date_maj"],
                    incident="",
                    retablissement="",
                )
            )
    if len({x["point"] for x in points}) != len(points):
        raise ValueError("doublon")
    ecrire("points20.csv", sorted(points, key=lambda x: x["point"]))


if __name__ == "__main__":
    produire(*map(Path, sys.argv[1:]))
