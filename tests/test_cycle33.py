import json, shutil, subprocess
from datetime import datetime, timezone
from pathlib import Path
import pytest
from scripts.fenetres33 import couverture, postes, progression, lire_flux
from scripts.conservation33 import D, restaurer
from scripts.archives33 import budgets
from scripts.echantillons import lire


def conforme(k, t):
    assert [{k: str(v) for k, v in x.items()} for x in t] == lire(k + "33.csv")


def test_mesure(tmp_path):
    restaurer(tmp_path)
    with pytest.raises(FileExistsError):
        restaurer(tmp_path)
    t = lire("originaux33.csv")
    conforme("visibilite", lire_flux(tmp_path, t))
    debut = datetime(2026, 12, 26, tzinfo=timezone.utc)
    conforme("couverture", couverture(t, debut))
    assert not any(x["complet"] for x in couverture(t, debut))
    assert progression(
        {"a": [2], "b": [4], "c": [4]}, {"a": [3], "b": [1], "d": [5]}
    ) == dict(communs=2, avances=1, reculs=1, entrees=1, sorties=1)
    with pytest.raises(ValueError):
        list(couverture(t[:-1], debut))


def test_parcours():
    conforme("postes", postes())
    assert [r["succes"] for r in postes()] == [2, 1, 2]


def test_reprise():
    t = json.loads((D / "essais.json").read_bytes())
    assert len(t) == 3 and {v[0]["application"] for v in t.values()} == {
        r["id"] for r in lire("reprise19.csv")
    }
    assert len({x["ressources"] for v in t.values() for x in v}) == 1
    for v in t.values():
        assert [x["mode"] for x in v] == ["vide", "complet", "natif", "tiers", "deux"]
        assert [x["code"] for x in v] == ["ENOTCACHED", 0, 0, 0, 0]
        assert all(
            x["application"] == v[0]["application"] and x["total_s"] > 0 for x in v[1:]
        )


def test_preuves():
    t = lire("justice33.csv")
    assert (
        len(t)
        == len({x["membre"] for x in t})
        == len({(x["acheteur"], x["objet"]) for x in t})
        == 20
    )
    assert sum(bool(x["date_paiement"]) for x in t) == 8
    p = {x["nom"]: x["sha256"] for x in lire("pieces33.csv")}
    for x, c in zip(t, lire("codage33.csv"), strict=True):
        assert all(x[k] == v for k, v in c.items())
        assert p["justice/" + x["membre"].replace("/", "_")] == x["sha256"]
        assert int(x["centimes"]) == int(x["montant"].replace(",", ""))
    assert (
        next(x["entreprise"] for x in t if x["dossier"] == "2506668") == "Guintoli SAS"
    )
    a, b = lire("romans33.csv")
    assert a["identifiant"] != b["identifiant"] and a["source"] != b["source"]
    assert all(a[k] == b[k] for k in ("siret", "montant", "notification", "acheteur"))
    assert sum(int(x["candidats"]) for x in lire("editions33.csv")) == 409
    assert len(lire("lampes33.csv")) == 8
    assert len(lire("municipalite33.csv")) == 12


def test_sessions():
    t = lire("energie33.csv")
    assert len(t) == 8
    assert [sum(int(x[k]) for x in t) for k in list(t[0])[1:8]] == [
        59233,
        59189,
        57868,
        57868,
        56351,
        55402,
        949,
    ]
    for x in t:
        assert int(x["positif"]) - int(x["succes"]) == int(x["ecart"])


def test_budget():
    conforme("budgets", budgets())
    for x in budgets():
        assert (
            x["net_centimes"]
            == 500000 * x["retours"] - x["cout_signal_centimes"] * x["instructions"]
        )


@pytest.mark.skipif(not shutil.which("node"), reason="Node absent")
def test_decision():
    subprocess.run(
        ["node", str(Path(__file__).with_name("decisions33.cjs"))], check=True
    )
