"""Contrôles hors réseau des preuves, dénominateurs et ruptures de série."""

from collections import Counter
from datetime import date, datetime
from statistics import median
import calendar
from scripts.echantillons import lire
from scripts.episodes22 import episodes
from scripts.fraicheur22 import rejouer
from scripts.identites17 import valide


def lignes(k):
    return lire(k + "22.csv")


def test_soldes():
    t = {x["decision"]: x for x in lignes("paiements")}
    assert len(t) == 10
    for k, ajout in [
        ("22DA01059", 38075374),
        ("20DA00174", 1849045),
        ("16DA01568", 2337162),
        ("14VE02750", 0),
    ]:
        assert int(t[k]["centimes1"]) + ajout == int(t[k]["reference_solde_centimes"])
    assert int(t["17LY04246"]["centimes1"]) == 43129890 + 1043040 - 4920000 - 13633558
    assert int(t["20PA02678"]["centimes1"]) == 930730536 + 50131782
    assert int(t["20PA00885"]["centimes1"]) == 358777024 + 13068639


def test_stock():
    t = lignes("couts")
    assert len(t) == 11 and sum(r["zero_compatible"] == "0" for r in t) == 5
    for r in t:
        n = int(r["repas"])
        a = int(r["achats"])
        c = int(r["moyenne_annexe6"])

        def donne(v):
            return (2 * (a + v) + n) // (2 * n) == c

        l, h = map(int, (r["variation_min"], r["variation_max"]))
        assert donne(l) and donne(h) and not donne(l - 1) and not donne(h + 1)
    assert len(lignes("emploi")) == 19


def test_organismes():
    u = {x["siren"]: x for x in lignes("unites")}
    assert len(u) == 102 and all(map(valide, u))
    t = lignes("organismes")
    assert len(t) == 280 and sum(not x["siren"] for x in t) == 1
    a = lire("acheteurs21.csv")
    for i, r in enumerate(a, 1):
        z = [x for x in t if int(x["ligne"]) == i]
        assert " | ".join(x["organisme"] for x in z) == r["nom"]
        if r["siren_propose"]:
            assert {x["siren"] for x in z} == {r["siren_propose"]}
        for x in z:
            if x["siren"]:
                assert u[x["siren"]]["creation"][:4] <= "20" + r["avis"][:2]
    assert {x["siren"] for x in t if x["organisme"] == "SDE 24"} == {"252401476"}


def test_attributions():
    t = lignes("territoires")
    assert len(t) == len(set(x["avis"] for x in t)) == 108
    d = lignes("decisions")
    assert len(d) == 116
    for x in d:
        if x["retenu"] == "1":
            assert x["reference"] == "1" and x["nature"] == "ATTRIBUTION"
        else:
            assert not x["titulaires"]
    assert sum(bool(x["mentions"]) for x in t) == 31
    assert {
        x["paire"] for x, y in zip(t[::2], t[1::2]) if x["mentions"] and y["mentions"]
    } == {x["origine"] for x in lignes("appariements")}
    assert len(lignes("appariements")) == 9
    assert next(x for x in t if x["avis"] == "21-474")["mentions"] == ""


def test_previsions():
    t = lignes("previsions")
    assert len(t) == len(set(x["avis"] for x in t)) == 3653
    assert {x["retour"] for x in t if x["retour"]} == {
        x["avis"] for x in lignes("retours")
    }
    assert sum(bool(x["observe"]) for x in t) == 89
    for x in t:
        d = date.fromisoformat(x["date"])
        assert (date(2026, 9, 30) - d).days >= 1643
        if x["observe"]:
            assert 270 <= (date.fromisoformat(x["observe"]) - d).days <= 1643

    def erreur(x, mode):
        d = date.fromisoformat(x["date"])
        m = int(mode if mode.isdigit() else x["mois"])
        y, q = divmod(d.year * 12 + d.month - 1 + m, 12)
        return abs(
            (
                date.fromisoformat(x["observe"])
                - date(y, q + 1, min(d.day, calendar.monthrange(y, q + 1)[1]))
            ).days
        )

    for z in lignes("scores"):
        mode = z["regle"]
        a = [
            x
            for x in t
            if mode != "aucune" and (mode != "explicite" or int(x["explicite"]))
        ]
        assert len(a) == int(z["alertes"])
        assert sum(
            erreur(x, mode) <= int(z["tolerance"]) for x in a if x["observe"]
        ) == int(z["justes"])
        assert sum(not x["observe"] for x in a) == int(z["sans_retour"])


def test_omissions():
    assert Counter(x["nature"] for x in lignes("omissions")) == {
        "APPEL_OFFRE": 35,
        "ATTRIBUTION": 61,
    }
    for mode, n in [("reception", 101), ("nature", 116)]:
        t = {x["avis"]: x["observe"] for x in lignes("previsions")}
        for x in lignes("candidats"):
            if mode == "nature" or x["reception"]:
                t[x["avis"]] = min(t[x["avis"]] or x["date"], x["date"])
        assert sum(map(bool, t.values())) == n
        for s in lignes("sensibilite"):
            if s["definition"] == mode and s["regle"] == "mixte":
                assert int(s["justes"]) == sum(
                    abs(
                        (
                            date.fromisoformat(t[x["avis"]])
                            - date.fromisoformat(x["cible"])
                        ).days
                    )
                    <= int(s["tolerance"])
                    for x in lignes("previsions")
                    if t[x["avis"]]
                )
    assert sum(int(x["retenu"]) for x in lignes("filtre")) == 1147


def test_parcs():
    t = lignes("releves")
    assert len(set(x["sha256"] for x in t)) == len(t) == 22
    assert len(lignes("disponibilite")) == 132
    a = list(rejouer())
    assert [{k: str(v) for k, v in x.items()} for x in a] == lignes("fraicheur")
    assert sum(x["parc"] for x in a if x["i"] == "1" and x["minutes"] == 5) == 5179
    e = lignes("episodes")
    assert [
        {k: str(v) for k, v in x.items()} for x in episodes(t, lignes("etats"))
    ] == e
    assert sum(x["debut"] == "transition" for x in e) == 20
    assert sum(x["fin"] == "retour publié" for x in e) == 23
    assert median(float(x["secondes"]) for x in e if x["secondes"]) == 121.7765
    for x in e:
        if x["secondes"]:
            assert (
                float(x["secondes"])
                == (
                    datetime.fromisoformat(x["message_retour"])
                    - datetime.fromisoformat(x["message"])
                ).total_seconds()
            )


def test_censure():
    t = [dict(i=i, sha256="x", fin=f"2026-01-01T00:0{i}:00") for i in [1, 2, 3]]
    a = [
        dict(i=x["i"], message=x["fin"], point="X", etat=v)
        for x, v in zip(t, ["en_service", "hors_service", "en_service"])
    ]
    assert list(episodes(t, a))[0]["secondes"] == 60
    assert not list(episodes(t[1:], a))[0]["secondes"]
    a[-1]["message"] = a[1]["message"]
    assert not list(episodes(t, a))[0]["secondes"]
    t[-1]["sha256"] = ""
    assert list(episodes(t, a))[0]["fin"] == "rupture de collecte"


def test_services():
    a = lignes("deploiements")
    assert len(a) == 27 and len(lignes("services")) == 54
    assert (
        sum(int(x["revisions"]) for x in a) == 9
        and sum(int(x["captures"]) for x in a) == 22
    )
    assert sum(x["site"] == "200" for x in a) == 10
    assert not any(x["production"] for x in a)


def test_regroupement_et_horloges():
    t = lignes("stations")
    assert len(t) == 20 and len({x["point"] for x in t}) == 15
    assert len({x["station"] for x in t}) == 12
    groups = Counter((x["station"], x["i"]) for x in t)
    assert len(groups) == 17
    assert all(int(x["simultanes"]) == groups[x["station"], x["i"]] for x in t)
    assert median(float(x["secondes_releves"]) for x in t if x["retour"]) == 120.252531


def test_reprises():
    t = lignes("essais")
    assert len(t) == 6
    assert [x["id"] for x in t[:3]] == [x["id"] for x in reversed(t[3:])]
    empreintes = {x["id"]: x["sha256"] for x in lire("reprise19.csv")}
    for x in t:
        assert x["archive"] == empreintes[x["id"]]
        assert x["code"] == "0" and "controle=" in x["journaux"]
        assert (
            abs(
                float(x["total_s"])
                - sum(
                    float(x[k] or 0)
                    for k in (
                        "preparation_s",
                        "installation_s",
                        "construction_et_base_s",
                        "controle_s",
                    )
                )
            )
            < 0.03
        )
