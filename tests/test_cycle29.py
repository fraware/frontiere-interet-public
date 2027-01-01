"""Relecture des sorties du cycle 29 sans accès au réseau."""

import json
from collections import Counter
import pytest
from scripts.echantillons import lire
from scripts.indicateurs29 import bilan, D
from scripts.entrainement29 import regles
from scripts.pieces29 import comptes, nominations, repas
from scripts.prealable29 import controler


def test_continuite():
    a = dict(
        fin="2027-01-01T10:00:00Z",
        parc="a",
        points=[["2027-01-01T09:00:00Z", "en_service"]],
    )
    b = dict(
        fin="2027-01-01T10:15:00Z",
        parc="a",
        points=[["2027-01-01T10:15:00Z", "hors_service"]],
    )
    assert bilan(a, b, 60)["SH"] == 1
    assert bilan(a, b, 59)["maintien"] == ""
    assert bilan(a, dict(b, points=a["points"]), 60)["repete"] == 1
    with pytest.raises(ValueError):
        bilan(b, a, 60)
    for x in lire("continuite29.csv"):
        assert sum(int(x[k]) for k in list(x)[6:19]) == int(x["parc"]) == 5179
        assert sum(int(x[k]) for k in ["SS", "SH", "HS", "HH"]) == int(x["eligibles"])
    assert [int(x["eligibles"]) for x in lire("continuite29.csv")[-3:]] == [11, 13, 14]


def test_retraits():
    assert regles(3, 1, 0, 0) is None
    with pytest.raises(ValueError):
        regles(3, 1, 3, 0)
    t = lire("retraits29.csv")
    assert set(Counter((x["exclusion"], x["bloc"]) for x in t).values()) == {8}
    a = [x for x in t if x["methode"] == "rare1"]
    assert len(a) == 494 and all(float(x["delta_zero"]) < 0 for x in a)
    assert max(int(x["abstentions"]) for x in a) == 74


def test_pieces():
    a, b = list(comptes())
    assert a["ecart"] == 8630 and b["ecart"] == 0
    assert Counter(x["effet"][:4] for x in nominations()) == {
        "2024": 17,
        "2025": 20,
        "2026": 19,
    }
    t = list(repas())
    assert all(abs(x["ecart_arrondi"]) <= 1 for x in t)
    assert t[3]["total"] - t[7]["total"] == t[3]["service"] - t[7]["service"] == 373
    a, b, c, d = lire("marches29.csv")
    assert list(a.values())[2:] == list(b.values())[2:]
    assert c["titulaire"] == d["titulaire"] and c["marche"] != d["marche"]
    for nom, g in [("actes", comptes), ("repas", repas), ("nominations", nominations)]:
        assert lire(nom + "29.csv") == [{k: str(v) for k, v in x.items()} for x in g()]


def test_essais():
    t = [x for v in json.loads((D / "reprise.json").read_bytes()).values() for x in v]
    assert len(t) == 9 and len({x["sha256"] for x in t}) == 1
    for m in ["temoin", "mono", "sans_cache"]:
        a = [x for x in t if x["mode"] == m]
        assert len({x["application"] for x in a}) == 3
        assert all(
            x["etat"] == ("ENOTCACHED" if m == "sans_cache" else "succès") for x in a
        )
    assert Counter(x["etat"] for x in lire("parcours29.csv")) == {
        "réussi": 20,
        "discordant": 4,
    }


def test_refus(tmp_path):
    with pytest.raises(ValueError):
        controler(tmp_path, "decp", ["institutionnel/decp/etat_ressources.json"])
    from scripts.publier_mise_a_jour_institutionnelle import PublicationRefusee

    with pytest.raises(PublicationRefusee):
        controler(tmp_path, "decp", ["README.md"])
