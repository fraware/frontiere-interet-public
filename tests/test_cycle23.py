"""Recalculs hors ligne du cycle 23 à partir des registres publiés."""

from scripts.echantillons import lire
from scripts.irve23 import parc, instant
from scripts.continuite23 import analyser
from scripts.heures23 import lire_heures, DEBUT
from scripts.selection23 import prevoir
from pathlib import Path
from datetime import timedelta, date
import json
from decimal import Decimal
from statistics import median
import pytest


def test_releves():
    ids = parc(Path("demande/etats22.csv"))
    rows = list(
        map(json.loads, Path("demande/releves23.jsonl").read_text().splitlines())
    )
    r = list(analyser(ids, rows, 120))
    assert [{k: str(v) for k, v in x.items()} for x in r] == lire("continuite23.csv")
    assert len(rows) == 8 and len(r) == 43
    for x in r:
        if x["parc"]:
            assert x["parc"] == sum(
                x[k]
                for k in ("absents", "anciens", "inconnus", "service", "hors_service")
            )
    assert [sum(x[k] or 0 for x in r) for k in ["sorties", "retours"]] == [3, 3]


def test_trous(tmp_path):
    ids = ["FR1234"]
    assert len(list(lire_heures(tmp_path, DEBUT + timedelta(days=31)))) == 720

    def point(minute, etat):
        b = f"id_pdc_itinerance,horodatage,etat_pdc\nFR1234,{DEBUT.isoformat()},{etat}\n".encode()
        return instant(ids, b, DEBUT + timedelta(minutes=minute))

    a, b = point(0, "en_service"), point(3, "hors_service")
    assert list(analyser(ids, [a, b], 120))[-1]["sorties"] == ""
    assert list(analyser(ids, [a, b], 180))[-1]["sorties"] == 1
    assert point(1441, "hors_service")["etats"] == "h"
    assert point(-1, "en_service")["etats"] == "X"
    with pytest.raises(ValueError):
        list(analyser(ids, [b, a], 120))


def test_ouvrages():
    t = lire("liens23.csv")
    assert len(set(x["avis"] for x in t) | set(x["attribution"] for x in t)) == 36
    for r in lire("ouvrages23.csv"):
        assert sorted(x["cote"] for x in t if x["origine"] == r["origine"]) == [
            "origine",
            "retour",
        ]


def test_avis():
    t = [r for m in range(1, 13) for r in lire(f"boamp_{m:02}_23.csv")]
    assert len(t) == len(set(r["avis"] for r in t)) == 8597
    assert [sum(int(r[k]) for r in t) for k in ("ancien", "strict", "large")] == [
        1351,
        3907,
        6052,
    ]
    for r in t:
        assert int(r["large"]) == (r["nature"] == "APPEL_OFFRE")
        if r["strict"] == "1" and r["ancien"] == "0":
            assert date.fromisoformat(r["reception"]) > date.fromisoformat(r["date"])


def test_selection():
    a = lire("alertes23.csv")
    t = a + lire("abstentions23.csv")
    assert (
        len({x["ancre"] for x in t}) == 6886
        and sum(bool(x["retour"]) for x in t) == 101
    )
    assert len(a) == 37 and sum(int(x["succes"]) for x in a) == 2
    assert prevoir([date(2023, 1, 1)])[1] is None
    for r in a:
        d = prevoir([date.fromisoformat(r[k]) for k in ("precedente", "derniere")])[1]
        assert str(d) == r["cible"]
        assert int(r["succes"]) == bool(
            r["observe"] and abs((date.fromisoformat(r["observe"]) - d).days) <= 90
        )
    assert {
        x[k]
        for x in lire("sequences23.csv")
        for k in ("avant", "ancre", "retour")
        if x[k]
    } == {x["avis"] for x in lire("pieces23.csv")}


def test_comptes():
    t = lire("clotures23.csv")
    assert len(set(x["seao"] for x in t)) == 642
    assert (
        sum(x["fin"].startswith("2024") and x["variation"] == "stable" for x in t)
        == 235
    )
    for r in t:
        assert Decimal(r["final_cad"]) - Decimal(r["initial_cad"]) == Decimal(
            r["ecart_cad"]
        )
    for r in lire("collectivites23.csv"):
        assert not r["charges_directes_executees_eur"]


def test_emploi():
    t = lire("offres23.csv")
    assert len(t) == 2167
    for r in lire("emploi23.csv"):
        v = [
            int(x["jours"])
            for x in t
            if x["jours"]
            and x["metier"] == r["metier"]
            and x["versant"] == r["versant"]
        ]
        assert len(v) == int(r["dates"])
        if len(v) >= 20:
            assert median(v) == float(r["mediane"])
        else:
            assert not r["mediane"]


def test_archives():
    ids = {x["id"]: x["sha256"] for x in lire("reprise19.csv")}
    for r in lire("reprises23.csv") + lire("agrements23.csv"):
        assert r["archive"] == ids[r["id"]]
    assert lire("agrements23.csv")[0]["code"] == "0"


def test_navigation():
    t = lire("parcours23.csv")
    assert len(t) == 27 and sum(bool(x["cible"]) for x in t) == 7
    assert sum(x["etat"] == "navigation vérifiée" for x in t) == 6
