"""Recalculs sur les observations gelées, sans appel réseau."""

from scripts.trajectoires18 import seuil, qualifier, lire
from scripts.identites17 import valide
from collections import Counter
import math


def test_paiements():
    t = lire("paiements18.csv")
    assert len(t) == 15 and sum(int(x["centimes"]) for x in t) == 46529772415
    assert sum(int(x["centimes"]) for x in t if x["agregat"] == "0") == 40375740753


def test_sites():
    t = lire("paires18.csv")
    assert len(t) == len(set(x["departement"] for x in t)) == 20
    ids = {x["siret_" + s] for x in t for s in "ab"}
    assert len(ids) == 40 and all(map(valide, ids))
    for x in t:
        for k, limite in [("repas_an_", 1.02), ("repas_jour_", 1.05)]:
            a, b = [int(x[k + s]) for s in "ab"]
            assert max(a, b) <= limite * min(a, b)


def test_seuils():
    assert seuil(10, 5, 50, 5, 0) == 25
    t = lire("seuils18.csv")
    assert len(t) == 324
    for x in t:
        annuite = (1 - 1.03 ** -int(x["ans"])) / 0.03
        assert (
            abs(
                float(x["seuil_annuel"])
                - int(x["poste"])
                - int(x["maintien"])
                - int(x["transition"]) / annuite
            )
            < 0.005
        )


def test_identites():
    key = lambda x: tuple(x[k] for k in ("avis", "contrat", "lot", "offre", "nom"))
    t = lire("identites18.csv")
    assert len(t) == 281 and Counter(map(key, t)) == Counter(
        key(x) for x in lire("identites17.csv") if not x["siren"]
    )
    assert all(
        valide(x["siren_propose"]) and x["unites_locales"] == "1"
        for x in t
        if x["siren_propose"]
    )


def test_actes():
    assert "contrôler" in qualifier("Renouvellement des compteurs")
    assert "contractuel" in qualifier("Renouvellement du marché")
    assert sum(bool(x["precedent"]) for x in lire("evenements18.csv")) == 17


def test_previsions():
    t = lire("prediction18.csv")
    assert len(t) == 592 and sum(int(x["retour"]) for x in t) == 10
    for r in lire("scores18.csv"):
        cas = [x for x in t if x["coupure"] == r["coupure"]]
        assert len(cas) == int(r["n"])
        for k in ("nul", "global_lisse", "secteur_lisse", "frequence"):
            assert math.isclose(
                sum((float(x[k]) - int(x["retour"])) ** 2 for x in cas) / len(cas),
                float(r[k]),
                abs_tol=5e-9,
            )


def test_cohorte():
    t = lire("cohorte18.csv")
    assert {(x["id"], x["horizon"]) for x in t} == {
        (r["id"], h) for r in lire("cohorte.csv") for h in ("3", "6", "12", "24")
    }
    assert len(t) == 200
    for x in t:
        if x["preuve"]:
            assert x["debut"] <= x["date_revision"][:10] < x["fin_exclue"]


def test_retrait():
    t = [
        r
        for r in lire("retrait18.csv")
        if r["champ"] == "strict" and r["retrait"] == "SGA INDUSTRIES"
    ]
    assert [r["autre_titulaire"] for r in t] == ["2", "0"]
    assert all(x["essais_reprise"] == "0" for x in t)


def test_liaisons():
    t = lire("liaisons18.csv")
    assert len(t) == 17
    assert sum(bool(x["avis_a"] and x["avis_b"]) for x in t) == 3
    assert all(
        x["procedure_a"] != x["procedure_b"]
        for x in t
        if x["procedure_a"] and x["procedure_b"]
    )


def test_compilation():
    t = lire("compilations18.csv")
    assert {x["id"] for x in t} == {
        x["id"] for x in lire("environnements17.csv") if x["etat"] == "concordant"
    }
    for x in t:
        assert len(x["sha256"]) == 64
        assert bool(x["commande"]) == bool(x["compilation"])
        assert bool(x["essai"]) == bool(x["resultat"])
