"""Contrôles de cohérence et contre-exemples du cycle 26."""

import hashlib, json
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal
import pytest
from scripts.echantillons import DOSSIER, lire
from scripts.reseaux26 import series, recouper, parc, ruptures, indicateurs
from scripts.ages26 import comparaison, bilan, datetime
from scripts.registre26 import taux, evenement, signature
from scripts import evaluer26
from scripts.identites26 import valide
from scripts.parcours26 import suivre, observations
from scripts.pieces26 import sensibilite


def test_heures():
    ids = parc(DOSSIER / "etats22.csv")
    rows = series()
    assert len(set(ids)) == 5179 and len(rows) == 6
    assert [i for i, x in enumerate(rows) if "erreur" in x] == [2, 3]
    for nom, f in [
        ("intervalles", recouper),
        ("ruptures", ruptures),
        ("reseaux", indicateurs),
    ]:
        assert lire(nom + "26.csv") == [
            {k: str(v) for k, v in x.items()} for x in f(ids, rows)
        ]
    v = [x for x in recouper(ids, rows) if x["deux_H_recents"]]
    assert [(x["deux_H_recents"], x["messages_distincts_min"]) for x in v] == [
        (8, 8),
        (6, 0),
    ]
    assert not any(x["hors_6h"] != "" for x in ruptures(ids, rows))


def test_horodatages():
    t = lire("ages26.csv")
    fin = datetime.fromisoformat(lire("age_source26.csv")[0]["instant"])
    assert [str(x["variation_s"]) for x in comparaison(t, fin)] == [
        x["variation_s"] for x in t
    ]
    assert lire("fraicheur26.csv") == [
        {k: str(v) for k, v in x.items()} for x in bilan(t)
    ]
    assert sum(x["horodatage"] == "avance" for x in t) == 36


def test_gel():
    for nom, h in json.loads((DOSSIER / "gel26.json").read_text()).items():
        assert hashlib.sha256((DOSSIER / nom).read_bytes()).hexdigest() == h
    a, b = lire("base26.csv"), lire("registre26.csv")
    assert len(a) == 689 and len({x["siren"] for x in b}) == len(b) == 113
    assert sum(int(x["observe"]) for x in a) == 13
    for x in b:
        assert float(x["probabilite"]) == taux(a, x["groupe"])
        assert float(x["reference"]) == round(14 / 691, 8)
        d = date.fromisoformat(x["centre"])
        assert (
            d - timedelta(days=90) == date.fromisoformat(x["debut"]) >= date(2027, 1, 1)
        )
        assert d + timedelta(days=90) == date.fromisoformat(x["fin"])


def test_fenetre(monkeypatch, tmp_path):
    x = lire("registre26.csv")[0]
    z = date.fromisoformat(x["fin"])

    def resultat(j):
        return next(evaluer26.evaluer([x], tmp_path, z + timedelta(days=j)))

    assert resultat(29)["observe"] == ""
    monkeypatch.setattr(evaluer26, "journee", lambda p, d: ([], None))
    assert resultat(30)["observe"] == 0

    def jour(p, d):
        if d == z:
            raise FileNotFoundError()
        return [], None

    monkeypatch.setattr(evaluer26, "journee", jour)
    assert resultat(30)["brier"] == ""
    s = x["objet"]
    assert evenement(
        s,
        z,
        [
            (z + timedelta(days=n), {"id": str(n)}, signature(s))
            for n in [-91, -90, 90, 91]
        ],
    ) == ["-90", "90"]


def test_avis():
    t = lire("candidats26.csv")
    assert len(t) == 318 and sum(x["identique"] == "0" for x in t) == 232
    assert Counter(x[k] for x in t for k in ("origine", "retour")) == {
        x["avis"]: int(x["apparitions"]) for x in lire("avis26.csv")
    }
    assert Counter(x["lecture"] for x in lire("lecture26.csv")) == {
        "fonction plausible": 12,
        "périmètre incertain": 7,
        "sites distincts": 11,
    }


def test_etablissements():
    t = lire("titulaires26.csv")
    assert len(t) == 131 and sum(int(x["etablissement_confirme"]) for x in t) == 130
    assert all(
        x["siren_confirme"] == x["siret"][:9]
        and valide(x["siret"]) == bool(int(x["etablissement_confirme"]))
        for x in t
    )


def test_retour():
    assert len(list(suivre(observations()))) == 15
    a = list(observations())[0]
    b = dict(a, instant="2026-12-31T00:00:00+00:00", etat="indéterminé")
    c = dict(a, instant="2026-12-31T00:05:00+00:00")
    assert list(suivre([a, b, c]))[-1]["premier_echec_au_succes_s"] == 300
    with pytest.raises(ValueError):
        list(suivre([a, a]))


def test_reprises():
    t = lire("machines26.csv")
    assert len(t) == 6 and len(set(x["worker"] for x in t)) == 2
    assert all(
        x["erreur"] == "ENOTCACHED" and x["rempli"] == x["code"] == "0" for x in t
    )
    assert sum(x["sans_base"] == "1" for x in t) == 4


def test_finances():
    t = lire("finances26.csv")
    assert len(t) == 29 and sum(bool(x["document"]) for x in t) == 17
    assert not any(x["preuve_reglement"] for x in t)
    v = list(sensibilite())
    assert len(v) == 33 and all(
        x["plafond_bas_eur"] <= x["plafond_haut_eur"] <= x["achats_eur"] for x in v
    )
    assert sum(x["plafond_bas_eur"] for x in v if x["hypothese_pct"] == 25) == Decimal(
        "122738.625"
    )


def test_postes():
    t = lire("offres26.csv")
    assert len(t) == len(set(x["reference"] for x in t)) == 121
    for x in t:
        if x["fin_moins_vacance_j"]:
            assert x["statut"] == "Vacant" and (
                date.fromisoformat(x["fin"]) - date.fromisoformat(x["vacance"])
            ).days == int(x["fin_moins_vacance_j"])


def test_anterieures():
    v = lire("anterieures26.csv")
    assert len({x["origine"] for x in v}) == len(v) == 60
    assert sum(int(x["ecart_j"]) < 0 for x in v) == 2
    for x in v:
        assert (
            date.fromisoformat(x["nouvelle"]) - date.fromisoformat(x["remplacee"])
        ).days == int(x["ecart_j"])


def test_chronologie():
    t = lire("chronologie26.csv")
    assert len(t) == 638 and sum(int(x["observe"]) for x in t) == 11
    for x in t:
        for p, b in [("probabilite", "brier"), ("reference", "brier_reference")]:
            assert (float(x[p]) - int(x["observe"])) ** 2 == pytest.approx(float(x[b]))
    assert sum(float(x["brier"]) - float(x["brier_reference"]) for x in t) > 0
