from scripts.echantillons import lire
from scripts.terrain11 import comparer, cout
from scripts.veille11 import differences
from scripts.edition11 import edition
from scripts.fenetres11 import ajouter
from scripts.suivi_sepia import normaliser
from hashlib import sha256
from collections import Counter
from decimal import Decimal
from datetime import date
import json, pytest


def test_annees():
    rows = [r for y in range(2023, 2026) for r in lire(f"signaux{y}.csv")]
    assert len(rows) == len(set(r["id"] for r in rows)) == 1198
    assert sum(int(r["avis"]) for r in lire("volumes.csv")) == 401510
    keys = {
        (r["acheteur"], r["secteur"])
        for r in lire("recurrence.csv")
        if r["exercices"] == "2023 2024 2025"
    }
    assert len(keys) == 13
    vals = lire("repetition.csv")
    assert {
        r["id"] for r in rows if (normaliser(r["acheteur"]), r["secteur"]) in keys
    } == {r["id"] for r in vals}
    assert len(vals) == 102 and sum(len(r["sha256"]) == 64 for r in vals) == 100
    assert len(set(r["procedure"] for r in vals if r["procedure"])) == 45


def test_paires():
    rows = lire("appariements.csv")
    assert len(rows) == len({r["siret"][:9] for r in rows}) == 100
    assert Counter(r["paire"] for r in rows) == {str(i): 2 for i in range(1, 51)}
    for a, b in zip(rows[::2], rows[1::2]):
        assert all(
            a[k] == b[k]
            for k in ("paire", "fonction", "cpv", "procedure", "mois", "nature")
        )
        assert not (
            {x[:9] for x in a["titulaires"].split()}
            & {x[:9] for x in b["titulaires"].split()}
        )
        x, y = sorted(Decimal(r["montant"]) for r in (a, b))
        assert x >= 10000 and y <= 2 * x
        assert (
            abs(
                (
                    date.fromisoformat(a["notification"])
                    - date.fromisoformat(b["notification"])
                ).days
            )
            == int(a["jours"])
            <= 180
        )


def test_horizons():
    assert ajouter(date(2024, 2, 29), 12) == date(2025, 2, 28)
    assert Counter(r["mois"] for r in lire("horizons.csv")) == dict.fromkeys(
        ["3", "6", "12", "24"], 50
    )
    a = lire("apres365.csv")
    assert len(a) == 32 and sum(not r["delai_jours"] for r in a) == 9
    assert all(int(r["delai_jours"]) > 365 for r in a if r["delai_jours"])


def test_interface(tmp_path):
    edition(tmp_path)
    p = tmp_path / "v1"
    idx = json.loads((p / "index.json").read_bytes())
    assert len(idx) == 11
    for x in idx.values():
        data = (p / x["fichier"]).read_bytes()
        assert (
            sha256(data).hexdigest() == x["sha256"]
            and len(json.loads(data)) == x["lignes"]
        )


def test_veille():
    rows = lire("avis_annuels.csv")
    profil = dict(secteurs=["IA"], termes=[], acheteurs=[], stades=[])
    a = [r for r in rows if r["date"] <= "2026-07-31"]
    _, b = differences(a, rows, profil)
    assert b["ajouts"] and not b["sorties"]
    _, c = differences(rows, rows, profil)
    assert not any(c[k] for k in ["ajouts", "revisions", "sorties"])
    r = next(r for r in rows if r["id"] in b["ajouts"])
    _, d = differences([r], [dict(r, objet="modification")], profil)
    assert d["revisions"] == [r["id"]]
    assert differences([r], [], profil)[1]["sorties"] == [r["id"]]


def test_lectures_synthetiques():
    a = [dict(r, domaine="IA", motif="test") for r in lire("sondage.csv")]
    assert comparer(a, a)["kappa"] is None
    with pytest.raises(ValueError):
        comparer(a, a[:-1])
    assert comparer(a, [dict(a[0], domaine="Santé")] + a[1:])["accords"] == 149


def test_cout():
    r = dict(
        etat="en cours",
        piece="test",
        heures_agent="4",
        taux_agent="20",
        heures_tuteur="1",
        taux_tuteur="50",
        formation_hors_salaires="100",
        secours="0",
        reprises="5",
    )
    assert cout(r) == 235
    with pytest.raises(ValueError):
        cout(dict(r, secours="-2"))
