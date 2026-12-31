"""Recalculs hors ligne sur les registres du cycle 24."""

from datetime import datetime, timedelta, date, timezone
from decimal import Decimal
from collections import Counter
import calendar
import pytest
from scripts.echantillons import lire
from scripts.contrats24 import analyser
from scripts.persistance24 import serie


def test_formulaires():
    t = lire("formulaires24.csv")
    assert len(t) == len({r["sha256"] for r in t}) == 2145
    assert {r["avis"] for r in t} == {
        x["avis"] for x in lire("indices23.csv") if x["statut"] == "inconnue"
    }
    assert sum(r["limite"] > r["publication"] for r in t) == 4
    assert sum(r["limite"] == r["diffusion"] for r in t) == 2
    assert all(bool(r["heure"]) == bool(r["limite"]) for r in t)


def test_horaires():
    d = datetime(2026, 12, 30, 18, tzinfo=timezone.utc)
    t = [
        dict(fin=(d + timedelta(hours=i)).isoformat(), etats="Hh", moins_une_heure="10")
        for i in range(10)
    ]
    t[6]["erreur"] = "rupture"
    r = list(serie(["a", "b"], t))
    assert r[5]["hors_sur_6_coupes"] == r[5]["sans_message_1h_sur_6_coupes"] == 1
    assert r[6]["service_24h"] == r[7]["hors_sur_2_coupes"] == ""
    assert r[8]["hors_sur_2_coupes"] == 1
    assert r[9]["hors_sur_6_coupes"] == ""
    with pytest.raises(ValueError):
        list(serie(["a", "b"], t[:2][::-1]))
    for x in lire("persistance24.csv"):
        if x["statut"] == "relevé":
            assert (
                sum(int(x[k]) for k in ["service_24h", "hors_24h", "indetermines"])
                == 5179
            )


def test_lots():
    o = {
        "LOTS": {"LOT": [{"DUREE_MOIS": "12"}, {"DUREE_AN": "1"}]},
        "CARACTERISTIQUES": {"RECONDUCTIONS": {"NB_RECONDUCTIONS": "3"}},
    }
    assert analyser(o)["prolongee"] == 48
    o["LOTS"]["LOT"][0]["DUREE_MOIS"] = "24"
    assert not analyser(o)["base"]
    o["LOTS"]["LOT"][0] = {}
    assert analyser(o)["motif"] == "lots incomplets"
    assert not analyser({"CONDITION_DELAI": {"VALIDITE_OFFRE": {"DUREE_AN": 1}}})[
        "base"
    ]


def test_retours():
    t = lire("contrats24.csv")
    assert len(t) == 3653
    r = lire("retours24.csv")
    assert len(r) == 89 and all(
        x["nature"] == "APPEL_OFFRE"
        and x["objet_identique"] == x["acheteur_identique"] == "1"
        for x in r
    )
    assert {(x["origine"], x["retour"], x["date"]) for x in r} == {
        (x["avis"], x["retour"], x["observe"]) for x in t if x["observe"]
    }


def test_rejeu():
    t = lire("contrats24.csv")
    for s in lire("scores24.csv"):
        n = hits = prev = obs = 0
        for x in t:
            d = date.fromisoformat(x["publication"])
            if s["periode"] != "ensemble" and str(d.year) not in s["periode"].split(
                "-"
            ):
                continue
            if s["champ"] != "tous":
                if not x["prolongee"]:
                    continue
                if s["champ"] == "lots" and x["alloti"] != "1":
                    continue
                if s["champ"] == "options" and not int(x["reconductions"] or 0):
                    continue
            n += 1
            obs += bool(x["observe"])
            m = x.get(s["regle"], s["regle"])
            if not m:
                continue
            prev += 1
            if not x["observe"]:
                continue
            year, month = divmod(12 * d.year + d.month - 1 + int(m), 12)
            target = date(
                year, month + 1, min(d.day, calendar.monthrange(year, month + 1)[1])
            )
            hits += abs((date.fromisoformat(x["observe"]) - target).days) <= int(
                s["jours"]
            )
        assert (n, obs, prev, hits) == tuple(
            int(s[k]) for k in ["series", "retours", "alertes", "succes"]
        )
        assert s["precision"] == (str(round(hits / prev, 6)) if prev else "")
        assert s["rappel"] == (str(round(hits / obs, 6)) if obs else "")


def test_ouvrages():
    t = lire("actifs24.csv")
    assert len(t) == 9
    for x in t:
        assert set(x["intersection"].split()) == set(x["codes_initiaux"].split()) & set(
            x["codes_suivants"].split()
        )
    assert sum(bool(x["intersection"]) for x in t) == 8


def test_soldes():
    t = lire("soldes24.csv")
    assert len({x["seao"] for x in t}) == 29
    for x in t:
        assert Decimal(x["initial"]) + Decimal(x["addition"]) == Decimal(x["final"])
        assert not x["preuve_reglement"] and not x["date_reglement"]


def test_charges():
    t = lire("charges24.csv")
    assert len(t) == 11
    assert sum(int(x["repas_min"]) != int(x["repas_max"]) for x in t) == 2
    assert sum(bool(x["operation_annoncee_eur"]) for x in t) == 2
    assert not any(x["energie_executee_eur"] for x in t)


def test_entrees():
    t = lire("entrees24.csv")
    assert sum(int(x["total"]) for x in t) == 172
    assert sum(int(x["concours"]) for x in t) == 44
    for x in t:
        assert sum(
            int(v)
            for k, v in x.items()
            if k
            in [
                "mutations",
                "mises_a_disposition",
                "detachements",
                "integrations",
                "reintegrations",
                "concours",
                "autres",
            ]
        ) == int(x["total"])
        assert not x["session"]


def test_machines():
    t = lire("machines24.csv")
    assert sorted(Counter(x["worker"] for x in t).values()) == [3, 3]
    assert len({(x["worker"], x["archive"]) for x in t}) == 6
    archives = {x["id"]: x["sha256"] for x in lire("reprise19.csv")}
    for x in t:
        assert x["code"] == "0" and x["archive"] == archives[x["id"]]
        assert abs(
            sum(
                Decimal(x[k] or 0)
                for k in [
                    "preparation_s",
                    "installation_s",
                    "construction_et_base_s",
                    "controle_s",
                ]
            )
            - Decimal(x["total_s"])
        ) <= Decimal("0.03")


def test_documents():
    t = lire("parcours24.csv")
    assert len(t) == 3 and all(
        len(x["sha_cible"]) == 64 and x["etat"] == "contrôlé" for x in t
    )


def test_dates_et_conflits():
    dates = {
        x["avis"]: (x["limite"], x["heure"])
        for x in lire("formulaires24.csv")
        if x["limite"]
    }
    assert dates == {
        "22-10424": ("2022-02-21", "15:00"),
        "22-30015": ("2022-04-07", "15:00"),
        "22-39303": ("2022-04-05", "12:00"),
        "22-59316": ("2022-05-17", "12:00"),
    }
    t = lire("couverture23.csv")
    assert sum(int(x["large"]) for x in t) == 6052
    assert sum(int(x["strict"]) for x in t) + len(dates) == 3911
    assert sum(x["statut"] == "conflit" for x in lire("indices23.csv")) == 10


def test_repetition_et_fraicheur():
    d = datetime(2026, 12, 30, 18, tzinfo=timezone.utc)
    t = [
        dict(fin=(d + timedelta(hours=i)).isoformat(), etats="HH", moins_une_heure=v)
        for i, v in enumerate(["11", "10", "11", "11", "11", "11"])
    ]
    r = list(serie(["a", "b"], t))
    assert [x["hors_sur_2_coupes"] for x in r] == ["", 1, 1, 2, 2, 2]
    assert r[-1]["hors_sur_6_coupes"] == 1
    assert r[-1]["sans_message_1h_sur_6_coupes"] == 0


def test_ecarts_apparies():
    t = lire("discordances24.csv")
    assert Counter((x["options"], x["fixe"]) for x in t) == {
        ("1", "1"): 3,
        ("1", "0"): 9,
        ("0", "1"): 7,
        ("0", "0"): 865,
    }
    assert {x["avis"] for x in t} == {
        x["avis"] for x in lire("contrats24.csv") if x["prolongee"]
    }


def test_decomposition_par_point():
    from pathlib import Path
    from scripts.heures23 import lire_heures, indicateurs
    from scripts.irve23 import parc

    ids = parc(Path("demande/etats22.csv"))
    rows = list(
        lire_heures(
            Path("demande/coupes24"),
            datetime.fromisoformat("2026-12-30T19:02:00+00:00"),
        )
    )
    a, b = rows
    assert (
        datetime.fromisoformat(b["fin"]) - datetime.fromisoformat(a["fin"])
    ).total_seconds() > 3600
    assert [{k: str(v) for k, v in x.items()} for x in serie(ids, rows)] == lire(
        "persistance24.csv"
    )
    assert [{k: str(v) for k, v in x.items()} for x in indicateurs(ids, rows)] == lire(
        "reseaux24.csv"
    )
    transitions = Counter(zip(a["etats"], b["etats"], strict=True))
    assert transitions["H", "S"] == transitions["S", "H"] == 6
    assert transitions["s", "S"] == 881 and transitions["-", "S"] == 1
    assert transitions["S", "s"] == 25 and transitions["S", "I"] == 0
    assert transitions["H", "H"] == 51
    recents = Counter(
        k[:5]
        for i, k in enumerate(ids)
        if all(
            x["etats"][i] == "H"
            and x["prises"][i] == "H"
            and x["moins_une_heure"][i] == "1"
            for x in rows
        )
    )
    assert recents == {"FRS14": 8}
