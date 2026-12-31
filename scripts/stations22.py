"""Contrôler la répétition des signaux par point et station, à la résolution de collecte."""

from datetime import datetime
import csv, sys
from pathlib import Path
from scripts.echantillons import lire, ecrire


def produire(p):
    t = [x for x in lire("episodes22.csv") if x["debut"] == "transition"]
    ids = {x["point"] for x in t}
    stations = {}
    with (p / "static").open(encoding="utf-8-sig") as f:
        for x in csv.DictReader(f):
            if x["id_pdc_itinerance"] in ids:
                stations[x["id_pdc_itinerance"]] = x["id_station_itinerance"]
    dates = {x["i"]: datetime.fromisoformat(x["fin"]) for x in lire("releves22.csv")}
    for x in t:
        station = stations[x["point"]]
        if not station:
            raise ValueError(x)
        a = dates[x["i"]]
        b = dates.get(x["retour"])
        yield dict(
            point=x["point"],
            station=station,
            i=x["i"],
            retour=x["retour"],
            secondes_messages=x["secondes"],
            secondes_releves=(b - a).total_seconds() if b else "",
            retard_initial_s=(a - datetime.fromisoformat(x["message"])).total_seconds(),
            simultanes=sum(
                y["i"] == x["i"] and stations[y["point"]] == station for y in t
            ),
        )


if __name__ == "__main__":
    ecrire("stations22.csv", list(produire(Path(sys.argv[1]))))
