from scripts.echantillons import lire
from scripts.retours17 import liens, prevoir, scores
from scripts.prevision17 import cas
from scripts.identites17 import valide
from scripts.indicateurs17 import concentration, couverture, par_lot, sdec
from fractions import Fraction
from datetime import date
import pytest


def meme(nom, rows):
    assert lire(nom + "17.csv") == [{k: str(v) for k, v in r.items()} for r in rows]


def test_cohorte():
    meme("retours", liens())
    rows = list(liens())
    assert len(rows) == len({r["id"] for r in rows}) == 129
    byid = {r["id"]: r for r in rows}
    for r in rows:
        if r["precedent"]:
            old = byid[r["precedent"]]
            assert (
                old["date"] <= r["date"]
                and old["fonction"] == r["fonction"]
                and old["acheteur"] == r["acheteur"]
            )


def test_anticipation():
    rows = list(prevoir())
    meme("previsions", rows)
    meme("scores", scores(rows))
    assert len(rows) == 226
    m = []
    for s in (0.4, 0.6, 0.8):
        t = list(cas(s))
        assert len(t) == 226
        m.extend(dict(seuil=s, **x) for x in scores(t))
    meme("validation", m)
    assert [r["observes"] for r in m[::2]] == [5, 3, 2]


def test_siren():
    assert not valide("000000000") and not valide("424246016")
    ns = {
        r["siren"]
        for r in lire("registre17.csv")
        if r["correspondance"] == "SIREN retrouvé"
    }
    ss = {
        r["siret"]
        for r in lire("etablissements17.csv")
        if r["etat"] in ["A", "F", "siège retrouvé"]
    }
    assert len(ns) == 210 and len(ss) == 213
    for r in lire("identites17.csv"):
        if r["siren"]:
            assert valide(r["siren"]) and r["siren"] in ns
        if r["siret"]:
            assert (
                valide(r["siret"]) and r["siret"] in ss and r["siret"][:9] == r["siren"]
            )


def test_couverture():
    assert couverture([None, None], 2) == (0, 1)
    assert couverture([0, 2, None, 3, float("inf")], 2) == (
        Fraction(2, 5),
        Fraction(3, 5),
    )
    with pytest.raises(ValueError):
        couverture([], 2)
    with pytest.raises(ValueError):
        concentration([set()])
    assert concentration([{"a", "b"}, {"b"}])["hhi"] == "5/8"
    meme("couverture", par_lot())
    meme("concentration", sdec())
    assert [r["hhi"] for r in sdec()] == ["2/9", "1", "17/81", "1"]


def test_activite():
    t = lire("activite17.csv")
    assert len({(r["id"], r["fenetre"]) for r in t}) == 96
    for r in t:
        if r["date_revision"]:
            assert r["debut"] <= r["date_revision"][:10] < r["fin_exclue"] and r[
                "revision"
            ].startswith("https://github.com/")
        if r["fenetre"].startswith("M"):
            assert (
                date.fromisoformat(r["fin_exclue"]) - date.fromisoformat(r["debut"])
            ).days == 90
    assert sum(bool(r["revision"]) for r in t if not r["fenetre"].startswith("M")) == 71


def test_installations():
    t = lire("environnements17.csv")
    assert len(t) == 25
    assert sum(r["etat"] == "concordant" for r in t) == 14
    assert all(
        int(r["paquets"]) > 0 and len(r["arbre"]) == 64
        for r in t
        if r["etat"] == "concordant"
    )


def test_volumes():
    sites = {r["site"]: r for r in lire("volumes17.csv")}
    assert 15500 + 24300 + 5000 == int(sites["Fourmies"]["minimum"])
    assert 36 * (4 * 580 + 100) == 87120 and 36 * (4 * 750 + 130) == 112680
    for r in lire("paires17.csv"):
        a, b = sites[r["a"]], sites[r["b"]]
        assert a["unite"] == b["unite"]
        assert round(int(b["maximum"]) / int(a["minimum"]), 4) == float(r["ratio_max"])
