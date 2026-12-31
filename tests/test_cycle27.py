"""Recomptages indépendants des résultats, limites et erreurs observables."""

import json, hashlib
from datetime import datetime, timedelta
from decimal import Decimal as D
from collections import Counter
import pytest
from scripts.echantillons import lire, DOSSIER
from scripts.campagne27 import figer, surveiller, verifier, parc
from scripts.rares27 import scores
from scripts.perimetres27 import comparer, unite
from scripts.postes27 import bilan


def test_heures():
    t = figer()
    assert len(t) == 18 and Counter(x["etat"] for x in t) == {
        "lecture": 6,
        "absent": 12,
    }
    assert [str(x["recents"]) for x in t] == [
        x["recents"] for x in lire("campagne27.csv")
    ]
    assert sum(x["hors_recents"] for x in t if x["etat"] == "lecture") == 58
    b = (DOSSIER / "coupes27/2026-12-31/11.jsonl").read_bytes()
    s = json.loads(b)
    h = datetime.fromisoformat(t[-1]["heure"])
    ids = parc(DOSSIER / "etats22.csv")
    assert sum(v == "1" for v in s["moins_une_heure"]) == 376
    for champ in ("parc", "source", "prises", "sha256", "etats", "moins_une_heure"):
        with pytest.raises(ValueError):
            verifier(json.dumps(dict(s, **{champ: "x"})), h, ids)
    with pytest.raises(ValueError):
        verifier(b, h - timedelta(hours=1), ids)


def test_surveillance(tmp_path):
    with pytest.raises(SystemExit):
        surveiller(tmp_path, datetime.fromisoformat("2026-12-31T12:11:00+00:00"))
    surveiller(tmp_path, datetime.fromisoformat("2027-01-31T12:11:00+00:00"))


def test_perimetres():
    a = {x["avis"]: x for x in lire("perimetres27.csv")}
    t = lire("candidats26.csv")
    assert len(a) == 468 and len(t) == 318

    def refaire(nom):
        assert [
            {k: str(v) for k, v in comparer(x, a[x["origine"]], a[x["retour"]]).items()}
            for x in t
        ] == lire(nom)

    refaire("paires27.csv")
    for x in lire("unites27.csv"):
        if x["siren"]:
            assert unite(x["siren"]) == x["siren"]
        assert not (x["conflit"] == "1" and x["siren"])
        a[x["avis"]]["siren"] = x["siren"]
    refaire("convergences27.csv")
    assert {
        x["origine"] for x in lire("convergences27.csv") if x["bilan"] == "concordance"
    } == {"19-168715", "20-146861"}


def test_previsions():
    t = lire("rares27.csv")
    assert len(t) == 638 and sum(int(x["y"]) for x in t) == 11
    for x in t:
        for k in ("n", "n_groupe", "positifs", "positifs_groupe", "y"):
            x[k] = int(x[k])
        assert float(x["rare1"]) == pytest.approx((x["positifs"] + 1) / (100 + x["n"]))
    assert [{k: str(v) for k, v in x.items()} for x in scores(t)] == lire(
        "scores27.csv"
    )
    for x in lire("scores27.csv"):
        if x["periode"] != "ensemble":
            continue
        erreur = sum((D(a[x["methode"]]) - D(a["y"])) ** 2 for a in t) / len(t)
        assert abs(erreur - D(x["brier"])) <= D("0.00000000005")


def test_reglements():
    for nom, n, m, total in [
        ("austin", 263, 34, "68178566.17"),
        ("chicago", 85, 49, "10892932.55"),
    ]:
        t = lire(nom + "27.csv")
        assert (
            len({(x["contrat"], x.get("ligne", x.get("bon"))) for x in t})
            == len(t)
            == n
        )
        assert len({x["contrat"] for x in t}) == m
        assert sum(D(x["montant_usd"]) for x in t) == D(total)
        assert all(
            x["date"].startswith("2025-") and x.get("statut", "Paid") == "Paid"
            for x in t
        )


def test_repas():
    for x in lire("repas27.csv"):
        assert D(x["production"]) + D(x["livraison"]) == D(x["somme"])
        assert round(
            D(x["production"]) / D(x["produits"]) + D(x["livraison"]) / D(x["livres"]),
            6,
        ) == D(x["calcul"])


def test_postes():
    t = lire("postes27.csv")
    assert len(set(x["reference"] for x in t)) == len(t) == 1074
    for x in t:
        if x["decalage_j"]:
            x["decalage_j"] = int(x["decalage_j"])
        if x["suite"]:
            assert 1 <= int(x["intervalle_j"]) <= 90
    assert [{k: str(v) for k, v in x.items()} for x in bilan(t)] == lire(
        "metiers27.csv"
    )


def test_autonomie():
    t = lire("machines27.csv")
    assert len(set((x["machine"], x["id"]) for x in t)) == len(t) == 6
    assert len(set(x["ressources"] for x in t)) == 2
    assert all(
        x["code"] == x["initial_code"] == "0" and int(x["octets"]) > 0 for x in t
    )


def test_parcours():
    t = lire("parcours27.csv")
    assert len(t) == 21 and len(set(x["service"] for x in t)) == 3
    assert all(
        x["etat"] == "contrôlé"
        and x["modifie"] != "1"
        and not x["premier_echec_au_succes_s"]
        for x in t
    )


def test_premiere_veille():
    from scripts.veille11 import initialiser, differences
    import xml.etree.ElementTree as ET

    t = lire("avis_annuels.csv")
    profil = json.loads((DOSSIER / "profil.json").read_bytes())
    flux, premier = initialiser(t, profil)
    assert premier["etat"]["avis"] and premier["edition_initiale"]
    assert all(premier[k] is None for k in ("ajouts", "revisions", "sorties"))
    assert not ET.fromstring(flux).findall(".//item")
    _, suivant = differences(t, t, profil)
    assert (
        suivant["etat"]["avis"] == premier["etat"]["avis"] and suivant["ajouts"] == []
    )
    with pytest.raises(ValueError):
        initialiser([], profil)
