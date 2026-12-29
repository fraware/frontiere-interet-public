"""Contrôles croisés sur les jeux conservés du cycle 19."""

from scripts.echantillons import lire
from scripts.identites17 import valide
from collections import Counter
from decimal import Decimal
from datetime import date


def test_depenses():
    for an in ("2024", "2025"):
        t = [Decimal(r["euros"]) for r in lire("depenses19.csv") if r["annee"] == an]
        assert len(t) == 5 and abs(t[0] - sum(t[1:])) <= Decimal(".02")
    assert {x["avis"] for x in lire("rapprochements19.csv")} == {"25-79803", "24-53922"}


def test_repas():
    t = lire("repas19.csv")
    assert len(t) == 3 and Decimal(t[-1]["ecart"]) == 118875
    for x in t:
        assert abs(
            Decimal(x["euros"]) / int(x["repas"]) - Decimal(x["unitaire_calcule"])
        ) < Decimal(".000005")
        assert Decimal(x["euros"]) - Decimal(x["ville"]) - Decimal(
            x["familles"]
        ) == Decimal(x["ecart"])
    assert [
        (x["siret_a"], x["siret_b"])
        for x in lire("recherche19.csv")
        if not x["cout_a"] and not x["cout_b"]
    ] == [(x["siret_a"], x["siret_b"]) for x in lire("paires18.csv")]


def test_identites():
    t = lire("annuaire19.csv")
    for r, x in zip(t, lire("identites18.csv"), strict=True):
        assert all(
            r[k] == x[k]
            for k in ("avis", "contrat", "lot", "offre", "nom", "siren_propose")
        )
        if r["nouveau"]:
            assert (
                not r["siren_propose"]
                and valide(r["nouveau"])
                and int(r["sites_concordants"]) > 0
            )
    assert sum(bool(r["nouveau"]) for r in t) == 51
    assert sum(r["etat"] == "SIREN et nom recoupés" for r in t) == 61


def test_fenetres():
    t = lire("observation19.csv")
    for r, x in zip(t, lire("cohorte18.csv"), strict=True):
        assert all(
            r[k] == x[k] for k in ("id", "debut", "fin_exclue", "source", "horizon")
        )
        if x["etat"] != "indisponible":
            assert all(r[k] == v for k, v in x.items())
        else:
            assert len(r["empreinte_reprise"]) == 64
        if r["preuve"]:
            assert r["debut"] <= r["date_revision"][:10] < r["fin_exclue"]
    assert Counter(x["etat"] for x in t) == {
        "révision": 81,
        "aucune révision": 11,
        "dépôt indéterminé": 108,
    }


def test_lots():
    t = lire("lots19.csv")
    assert {(r["avant"], r["apres"], r["phase"]) for r in t} == {
        (x["consultation_a"], x["consultation_b"], s)
        for x in lire("liaisons18.csv")
        for s in "ab"
    }
    pairs = lire("transitions19.csv")
    assert len(pairs) == 2
    for x in pairs:
        for s in "ab":
            rows = [
                z
                for z in lire("attributions15.csv")
                if z["avis"] == x["avis_" + s] and z["lot"] == x["lot_" + s]
            ]
            assert set(x["references_" + s].split()) == {z["reference"] for z in rows}
            assert set(x["titulaires_" + s].split(" | ")) == {
                z["titulaires"] for z in rows
            }


def test_temps():
    t = lire("temps19.csv")
    assert len({(x["id"], x["lot"]) for x in t}) == 358
    assert sum(bool(x["options"]) for x in t) == 38
    for x in t:
        d = date.fromisoformat(x["borne"])
        for i, s in enumerate(x["options"].split(), 1):
            assert d.replace(year=d.year + i) == date.fromisoformat(s)
        assert len(x["revues"].split()) == 1 + len(x["options"].split())
