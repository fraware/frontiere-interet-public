from datetime import datetime, timezone, timedelta
from collections import Counter
import json
from statistics import mean
import pytest
from scripts.echantillons import lire
from scripts.mesures28 import D, developper, comparer, bilan, retours
from scripts.dossiers28 import machines, repas
from scripts.maintenance28 import revue


def lignes(t):
    return [{k: str(v) for k, v in x.items()} for x in t]


def test_rejeu_messages():
    t = developper(json.loads((D / "etats.json").read_bytes()))
    assert lignes(bilan(t)) == lire("messages28.csv")
    for a, b, n, rep in zip(t[:-1], t[1:], [229, 388], [4787, 4628], strict=True):
        p = [(x, y) for x, y in zip(a["points"], b["points"], strict=True) if x and y]
        assert (
            sum(
                datetime.fromisoformat(x[0]) < datetime.fromisoformat(y[0])
                for x, y in p
            )
            == n
        )
        assert sum(x == y for x, y in p) == rep
        assert n + rep == 5016
    assert len({x["sha256"] for x in t}) == 3


def test_contradiction():
    t = datetime.now(timezone.utc)
    u = t + timedelta(hours=1)
    x = [t.isoformat(), "en_service"]
    assert comparer(x, [x[0], "hors_service"], t, u) == "contradiction"
    assert comparer(x, None, t, u) == "absent"
    assert (
        comparer(x, [(u + timedelta(hours=1)).isoformat(), "x"], t, u)
        == "date_invalide"
    )
    assert (
        comparer(x, [(t - timedelta(hours=1)).isoformat(), "x"], t, u) == "regression"
    )


def test_retour():
    t = [
        dict(
            service="a",
            instant=f"2026-12-31T0{i}:00:00+00:00",
            etat=s,
            sha="x" if s == "contrôlé" else "",
        )
        for i, s in enumerate(["contrôlé", "indéterminé", "indéterminé", "contrôlé"])
    ]
    assert [x["retour_observe_s"] for x in retours(t)] == ["", "", "", 3600]
    with pytest.raises(ValueError):
        list(retours(t + t))
    assert Counter(x["service"] for x in lire("retours28.csv")) == {
        "oilhi": 8,
        "data.etat": 8,
        "services-web-anct": 8,
    }


def test_reprises():
    assert lignes(machines()) == lire("transferts28.csv")
    assert len(list(machines())) == 6


def test_comptes():
    assert lignes(repas()) == lire("cantines28.csv")
    t = lire("revisions28.csv")
    assert len(t) == len(set(x["bon"] for x in t)) == 85
    assert len(set(x["contrat"] for x in t if x["revisions"])) == 25
    assert not any(x["facture"] or x["reception"] or x["solde"] for x in t)
    assert len(set(x["suite"] for x in lire("emplois28.csv"))) == 3


def test_acheteur():
    t = lire("notifications28.csv")
    assert (
        len(t) == 2
        and len({x["identifiant"] for x in t}) == 1
        and t[0]["titulaire"] != t[1]["titulaire"]
    )
    assert len({x["avis"] for x in lire("avis28.csv")}) == 5


def test_scores():
    t = lire("rares27.csv")
    assert len(t) == 638 and sum(int(x["y"]) for x in t) == 11
    for x in lire("risques28.csv"):
        m = x["methode"]

        def d(z):
            return mean(float(v[m]) ** 2 - 2 * int(v["y"]) * float(v[m]) for v in z)

        assert d(t) == pytest.approx(float(x["delta"]), abs=1e-10)
        assert max(
            d([v for v in t if v["ouverture"][:4] != a])
            for a in set(u["ouverture"][:4] for u in t)
        ) == pytest.approx(float(x["pire_sans_annee"]), abs=1e-10)


def test_procedures():
    # Une évolution de la procédure doit faire évoluer le registre actuel.
    assert list(revue()) == lire("procedures28.csv")
    assert Counter(x["decision"] for x in revue()) == {
        "condition historique conservée": 19,
        "commande manuelle": 11,
        "calendrier et commande manuelle": 4,
    }


def test_regroupement():
    from decimal import Decimal
    from scripts.mandats28 import groupes

    t = lire("austin27.csv")
    g = list(groupes(t))
    assert lignes(g) == lire("mandats28.csv")
    assert sum(x["lignes"] for x in g) == 263 and len(g) == 136
    assert sum(x["montant_usd"] for x in g) == Decimal("68178566.17")
    with pytest.raises(ValueError):
        list(groupes(t + t[:1]))
