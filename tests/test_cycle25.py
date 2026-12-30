"""Recalculs hors ligne, données figées et tests de rupture synthétiques."""

from datetime import datetime, date, timedelta, timezone
from collections import Counter
import json, hashlib
from pathlib import Path
from statistics import median
from decimal import Decimal
import pytest
from scripts.echantillons import lire
from scripts.irve23 import URL, parc
from scripts.ruptures25 import ruptures, produire
from scripts.rectificatifs25 import bilan
from scripts.pieces25 import repas
from scripts.prevision25 import previsions, scores


def comparer(rows, f):
    assert [{k: str(v) for k, v in x.items()} for x in rows] == lire(f + ".csv")


def echantillon():
    ids = ["alpha1", "alpha2", "bravo1"]
    h = hashlib.sha256("\n".join(ids).encode()).hexdigest()
    origine = datetime(2026, 1, 1, tzinfo=timezone.utc)
    return ids, [
        dict(
            fin=(origine + timedelta(hours=i)).isoformat(),
            source=URL,
            parc=h,
            prises="HH-",
            etats="HH-",
            moins_une_heure="11-",
        )
        for i in range(73)
    ]


@pytest.mark.parametrize("h", [6, 12, 24, 72])
def test_durees(h):
    ids, t = echantillon()
    r = list(ruptures(ids, t))
    assert r[2 * h - 2][f"hors_{h}h"] == ""
    assert r[2 * h][f"hors_{h}h"] == 2
    assert r[2 * h + 1][f"silence_{h}h"] == 1
    t[h - 1]["moins_une_heure"] = "00-"
    s = list(ruptures(ids, t))
    assert s[2 * h][f"hors_{h}h"] == 0
    assert s[2 * h - 2]["perte_collective"] == 1
    del t[h - 1]
    assert list(ruptures(ids, t))[2 * h - 2][f"hors_{h}h"] == ""


def test_observations():
    t = produire()
    assert len(t) == 5 and sum("erreur" in x for x in t) == 2
    comparer(ruptures(parc(Path("demande/etats22.csv")), t), "ruptures25")
    r = t[-1]
    assert r["moins_une_heure"].count("1") == 92
    assert (
        sum(
            i == "H" and j == "1"
            for i, j in zip(r["etats"], r["moins_une_heure"], strict=True)
        )
        == 6
    )
    assert all(x["hors_6h"] == "" for x in lire("ruptures25.csv"))


def test_revisions():
    t = lire("rectificatifs25.csv")
    assert len(t) == len(set(x["avis"] for x in t)) == 224
    assert {x["avis"] for x in t} == {x["avis"] for x in lire("archives25.csv")}
    comparer(bilan(t), "reports25")
    r = lire("reports25.csv")
    assert len(r) == 2141 and sum(bool(x["revision"]) for x in r) == 148
    assert sum(x["ecart_diffusion"] == "1" for x in r) == 28
    for x in t:
        if x["revision"]:
            assert x["revision"] > x["publication"] and (
                x["revision"] in x["dates"] or x["avis"] == "22-117608"
            )


def test_marche():
    t = lire("filtre25.csv")
    assert len(t) == 118 and len(set(x["origine"] for x in t)) == 87
    assert len(lire("acheteurs25.csv")) == 65
    assert len(lire("attributions25.csv")) == 193
    for x in t:
        x["mois"] = int(x["mois"])
    v = list(previsions(t))
    comparer(v, "previsions25")
    comparer(scores(v), "scores25")
    assert len(v) == 47 and sum(bool(x["observe"]) for x in v) == 5
    assert sum(bool(x["rangs"]) for x in lire("ouvrages25.csv")) == 3
    for x in v:
        assert x["origine"] < x["notification"] <= x["origine"] + timedelta(days=180)
        assert (x["fin"] - x["anticipee"]).days == 90
    for s in lire("scores25.csv"):
        g = [
            x
            for x in v
            if s["periode"] == "ensemble"
            or (x["origine"].year <= 2020) == (s["periode"] == "2019-2020")
        ]
        for h in (30, 90, 180):
            assert int(s[f"justes_{h}j"]) == sum(
                bool(x["observe"])
                and abs(
                    date.fromisoformat(x["observe"]).toordinal()
                    - date.fromisoformat(str(x[s["regle"]])).toordinal()
                )
                <= h
                for x in g
            )


def test_machines():
    t = lire("machines25.csv")
    assert len(t) == 48 and len({x["worker"] for x in t}) == 16
    assert Counter(x["statut"] for x in t) == {
        "succès": 40,
        "échec": 4,
        "EBADENGINE": 4,
    }
    for x in t:
        assert (x["statut"] != "succès") == (
            x["application"].startswith("agrements") and x["node"].startswith("24")
        )
        assert bool(x["total_s"]) == (x["statut"] == "succès")
    for r in lire("dispersion25.csv"):
        a = [
            Decimal(x["total_s"])
            for x in t
            if x["total_s"] and all(x[k] == r[k] for k in ["application", "os", "node"])
        ]
        assert len(a) == int(r["reussites"])
        if a:
            assert median(a) == Decimal(r["mediane"])


def test_pieces():
    comparer(repas(), "repas25")
    assert len(lire("reglements25.csv")) == 29 and not any(
        x["paiement"] for x in lire("reglements25.csv")
    )
    assert len({x["reference"] for x in lire("engagements25.csv")}) == 6
    assert [(x["entrees"], x["concours"]) for x in lire("entrees25.csv")] == [
        ("124", "56"),
        ("172", "44"),
    ]
    assert sum(bool(x["enveloppe_min"]) for x in lire("repas25.csv")) == 10


def test_parcours():
    t = [
        json.loads(p.read_text())
        for p in sorted(Path("demande/parcours25").glob("*.json"))
    ]
    assert len(t) >= 2
    for r in t:
        assert {x["service"] for x in r} == {"oilhi", "services-web-anct", "data.etat"}
        assert all(x["etat"] == "contrôlé" and len(x["sha_cible"]) == 64 for x in r)


def test_age():
    from scripts.fraicheur25 import resumer

    t = lire("ages25.csv")
    assert [x["point"] for x in t] == parc(Path("demande/etats22.csv"))
    comparer(resumer(t), "fraicheur25")
    assert [
        sum(float(x["age_secondes"] or -1) >= h * 3600 for x in t)
        for h in (6, 12, 24, 72)
    ] == [4426, 3911, 3015, 1890]


def test_sensibilite():
    t = lire("seuils25.csv")
    assert len(t) == 505
    assert max(Decimal(x["gain_net"]) for x in t) == Decimal("-863.23")
    for facteur in {x["facteur"] for x in t}:
        v = [Decimal(x["gain_avant_frais"]) for x in t if x["facteur"] == facteur]
        assert len(v) == 101 and v[0] == 0 and v == sorted(v)
    assert (
        min(
            i
            for i in range(101)
            if Decimal(t[5 * i]["gain_net"]) > Decimal(t[5 * i + 3]["gain_net"])
        )
        == 93
    )
