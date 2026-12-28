from scripts.mesures16 import seuils, historique, suites, lots
from scripts.echantillons import lire
from decimal import Decimal
from itertools import product


def test_registres_reproduits():
    for nom, f in [
        ("sensibilite", seuils),
        ("historique", historique),
        ("successions", suites),
        ("continuite", lots),
    ]:
        assert [{k: str(v) for k, v in r.items()} for r in f()] == lire(nom + "16.csv")


def test_bornes_par_les_quatre_coins():
    for r in seuils():
        for k in (5, 10, 20, 30, 50):
            z = [
                Decimal(r["a"]) * (100 + x) - Decimal(r["b"]) * (100 + y)
                for x, y in product((-k, k), repeat=2)
            ]
            assert (min(z) < 0 < max(z)) == (
                r["variation_" + str(k)] == "deux ordres possibles"
            )


def test_denominateurs():
    h = list(historique())
    assert len(h) == 26 and sum(r["lots"] for r in h) == 106
    assert [sum(bool(r[k]) for r in h) for k in ("avant", "proche", "apres")] == [
        3,
        1,
        0,
    ]
    assert len(list(suites())) == 84
    assert [
        (r["lot_a"], r["lot_b"]) for r in lots() if r["portee"].startswith("même")
    ] == [(1, 1), (3, 2)]


def test_sources():
    t = lire("reprise16.csv")
    assert len({r["id"] for r in t}) == 69
    assert sum(r["verification"] == "objet concordant" for r in t) == 52
    assert all(len(r["empreinte"]) == 64 for r in t if r["fichier"])
    assert len(lire("couts16.csv")) == 12
    assert (
        sum(r["trace_attribuable_apres_seuil"] == "oui" for r in lire("traces16.csv"))
        == 7
    )
