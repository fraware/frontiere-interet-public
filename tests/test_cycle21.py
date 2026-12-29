"""Contrôles indépendants des dénominateurs et des résultats publiés."""

from scripts.echantillons import lire
from scripts.identites17 import valide
from datetime import date, datetime
from decimal import Decimal
from collections import Counter
import statistics


def test_clotures():
    t = lire("clotures21.csv")
    assert len(t) == len({x["seao"] for x in t}) == 10
    assert sum(Decimal(x["ecart_cad"]) == 0 for x in t) == 6
    for x in t:
        assert x["neq"] and x["adjudication"][:4] == x["fin"][:4] == "2024"
        assert x["adjudication"] <= x["fin"] <= x["publication"]
        assert Decimal(x["initial_cad"]) + Decimal(x["ecart_cad"]) == Decimal(
            x["final_cad"]
        )


def test_divergences():
    t = lire("ecarts21.csv")
    assert len(t) == 5
    for x in t:
        n = int(x["repas"])
        p = int(x["publie_centimes"])
        a = int(x["achats_centimes"])
        assert not int(x["borne_min"]) <= n <= int(x["borne_max"])
        for c in ("borne_min", "borne_max"):
            k = int(x[c])
            assert (2 * a + k) // (2 * k) == p
    u = lire("charges21.csv")
    assert (
        len(u) == 11 and sum(r["repas_tableau2"] != r["repas_annexe6"] for r in u) == 2
    )
    assert all(not x["personnel_eur"] and not x["energie_eur"] for x in u)


def test_mentions():
    t = lire("acheteurs21.csv")
    assert len(t) == 189
    assert Counter(
        (x["avis"], x["lot"], x["contrat"], x["offre"], x["titulaire"]) for x in t
    ) == Counter(
        (x["avis"], x["lot"], x["contrat"], x["offre"], x["nom"])
        for x in lire("recoupement20.csv")
        if not x["acheteur"]
    )
    v = [r["siren_propose"] for r in t if r["siren_propose"]]
    assert len(v) == 167 and len(set(v)) == 69 and all(map(valide, v))
    assert sum("|" in x["nom"] and not x["siren_propose"] for x in t) == 20
    assert len(lire("sources_acheteurs21.csv")) == 111


def test_retours():
    t = lire("retours_bruts21.csv")
    assert len(t) == len({r["acheteur"] for r in t}) == 82
    assert len({r[k] for r in t for k in ("origine", "retour")}) == 164
    assert len(lire("reseaux21.csv")) == 63
    assert [x["retour"] for x in lire("retours21.csv")] == [x["retour"] for x in t[:50]]
    for row in lire("scores21.csv"):
        errors = []
        for r in (
            lire("perimetres21.csv")
            if row["panel"] == "périmètre constant"
            else t[: int(row["n"])]
        ):
            d = date.fromisoformat(r["publication"])
            y = date.fromisoformat(r["date_retour"])
            assert (y - d).days == int(r["jours"])
            errors.append(
                abs((date(d.year + int(row["annees"]), d.month, d.day) - y).days)
            )
        assert statistics.median(errors) == float(row["erreur_absolue_mediane"])
        for j in (90, 180):
            assert sum(e <= j for e in errors) == int(row[f"dans_{j}j"])


def test_captures():
    t = lire("archives21.csv")
    assert len(t) == 108
    captures = [x for x in t if x["etat"] == "capture dans la fenêtre"]
    assert len(captures) == 22 and len(set(x["id"] for x in captures)) == 11
    for x in captures:
        d = datetime.strptime(x["capture"].split("/web/")[1][:8], "%Y%m%d").date()
        assert x["debut"] <= str(d) < x["fin_exclue"]


def test_rejouer_inventaire():
    etats = {}
    journal = lire("etats21.csv")
    ids = {x["point"] for x in lire("points20.csv")}
    for r in lire("charge21.csv"):
        for x in journal:
            if x["releve"] == r["releve"]:
                assert x["horodatage_utc"] <= r["fin_lecture_utc"]
                etats[x["point"]] = x["etat"]
        assert set(etats) == ids
        assert sum(v == "hors_service" for v in etats.values()) == int(
            r["hors_service"]
        )
    assert len(etats) == 1122 and etats["FRS14EZID3034CP1"] == "hors_service"


def test_mesures():
    t = lire("mesures21.csv")
    assert len(t) == 3
    assert {x["archive"] for x in t} == {x["sha256"] for x in lire("reprise19.csv")}
    for x in t:
        assert x["code"] == "0"
        assert (
            abs(
                sum(
                    float(x[k] or 0)
                    for k in (
                        "preparation_s",
                        "installation_s",
                        "construction_et_base_s",
                        "controle_s",
                    )
                )
                - float(x["total_s"])
            )
            <= 0.021
        )


def test_calendriers():
    from scripts.durees21 import cible, duree

    assert duree('{"DUREE_AN":"4","DUREE_MOIS":"12"}')[0] == 48
    assert duree("{}")[0] == 36
    assert cible(date(2024, 2, 29), 12) == date(2025, 2, 28)
    t = lire("durees21.csv")
    assert len(t) == 82
    assert sum(abs(int(r["erreur_j"])) <= 90 for r in t) == 22
    assert statistics.median(abs(int(r["erreur_j"])) for r in t[:50]) == 469
    assert len(lire("perimetres21.csv")) == 54
    assert sum(x["code"] == "-9" for x in lire("chronometre21.csv")) == 1
