"""Contrôles de conservation, cas limites et contre-calculs."""

from collections import Counter
from fractions import Fraction
from decimal import Decimal
import shutil, subprocess
import pytest
from scripts.echantillons import DOSSIER, lire
from scripts.bornes37 import A, B, plancher, conflits
from scripts.belib37 import distance, norm
from scripts.edition37 import page
from scripts.marches37 import valide, hhi


def test_adresses():
    assert norm("5, av. d’Été") == norm("5 avenue d ete")
    assert 110 < distance((48, 2), (48.001, 2)) < 112
    for f, k, n in [("sites37.csv", "site", 43), ("zones37.csv", "site17", 23)]:
        a = [x for x in lire(f) if x[k]]
        assert len(a) == len({x[k] for x in a}) == n
        assert all(float(x["metres"]) <= 50 and x["dans_50"] == "1" for x in a)
    assert len({x["station19"] for x in lire("sites37.csv")}) == 89
    assert (
        len({p for x in lire("sites37.csv") for p in x["points19"].split("|")}) == 270
    )
    assert (
        sum(
            bool(x["site17"]) and x["site17"] == x["site19"]
            for x in lire("zones37.csv")
        )
        == 20
    )


def test_intervalles():
    assert B - A == 61 * 86400
    assert conflits({1: [(1, 10, "a"), (1, 2, "b"), (5, 6, "c"), (10, 11, "d")]}) == {
        "a",
        "b",
        "c",
    }
    assert plancher([1, 4, 2], 1, 2) == Fraction(3, 2 * (B - A))
    assert plancher([], 0, 1) == 0
    assert sum(int(x["sessions"]) for x in lire("exclusions37.csv")) == 6808


def test_sensibilite():
    s = lire("service37.csv")
    assert len(s) == 60
    t = {
        (x["plafond"], int(x["erreurs_max"]), x["delai_s"]): float(x["minimum_pct"])
        for x in s
    }
    for x in s:
        if x["plafond"] != "par position" and x["erreurs_max"] == "0":
            assert (
                abs(
                    float(x["minimum_pct"])
                    - 100 * int(x["wh"]) / (22000 * 61 * 24 * 107)
                )
                < 5.1e-8
            )
    for p, _, _ in t:
        for k in [0, 1, 10, 100]:
            a = [t[p, k, d] for d in ["60", "300", "3600", "86400", "libre"]]
            assert a == sorted(a)
        for d in ["60", "300", "3600", "86400", "libre"]:
            a = [t[p, k, d] for k in [0, 1, 10, 100]]
            assert a == sorted(a, reverse=True)


def test_marches():
    a = lire("chateaudun37.csv")
    assert (
        len(a) == 13
        and len({x["lot"] for x in a}) == 11
        and all(Decimal(x["ecart"]) == 0 for x in a)
    )
    assert sum(x["lot"] == "3" for x in a) == 2
    assert [int(r["ecart"]) for r in lire("ecarts37.csv")] == [
        0,
        0,
        0,
        -314988,
        0,
        2487251,
    ]
    assert valide("44775408600299") and not valide("44775408600298")
    assert hhi("AABB") == 5000
    b = lire("concentration37.csv")
    assert (
        len(b) == 649
        and sum(float(x["initial"]) < float(x["scenario"]) for x in b) == 12
    )
    assert all(float(x["scenario"]) >= float(x["initial"]) for x in b)
    assert sum(int(x["n"]) for x in lire("delais37.csv")) == 4116


def test_machines():
    a = lire("reprises37.csv")
    assert len(a) == 16
    for arch in ["x64", "arm64"]:
        b = [r for r in a if r["architecture"] == arch]
        assert [int(x["code"]) for x in b if x["variante"] == "postgres.js"] == [23, 0]
        assert all(int(x["code"]) == 0 for x in b if x["variante"] == "origine")
        assert [x["requetes_pilote"] for x in b if x["variante"] == "postgres.js"] == [
            "62",
            "170",
        ]


def test_parcours():
    a = lire("sondes37.csv")
    assert len({(x["poste"], x["numero"], x["service"]) for x in a}) == len(a) == 72
    assert Counter(x["lecture"] for x in lire("vagues37.csv")) == {
        "réussite": 16,
        "refus différentiel": 8,
    }
    assert Counter((x["asn"], x["resultat"]) for x in a if x["service"] == "oilhi") == {
        ("AS8075", "HTTP 403"): 16,
        ("AS13335", "9 publications distinctes"): 8,
    }


def test_publication():
    assert page() == (DOSSIER / "arbitrage37.html").read_text()
    if not shutil.which("node"):
        pytest.skip("Node absent")
    assert subprocess.check_output(["node", "tests/reserve37.cjs"]).strip() == b"288"
