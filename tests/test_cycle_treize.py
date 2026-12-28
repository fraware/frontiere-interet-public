import json, re, sqlite3
from decimal import Decimal
from hashlib import sha256
from scripts.edition13 import lire, produire
from scripts.actualiser12 import FILTRES


def test_paires():
    a = lire("strictes.csv")
    assert len(set(r["siret"][:9] for r in a)) == 40
    for i in range(1, 21):
        x, y = [r for r in a if int(r["paire"]) == i]
        for (
            k
        ) in (
            "fonction cpv mois procedure nature forme technique prix execution".split()
        ):
            assert x[k] and x[k] == y[k]
        assert not {t[:9] for t in x["titulaires"].split()} & {
            t[:9] for t in y["titulaires"].split()
        }
        lo, hi = sorted(Decimal(r["montant"]) for r in [x, y])
        assert hi <= 2 * lo and int(x["jours"]) <= 180


def test_rouen():
    r = lire("lecture13.csv")
    assert len(set(x["id"] for x in r)) == 750
    assert sum(bool(a["signal"]) for a in r) == 5
    extra = lire("extension13.csv")
    assert len(set(x["id"] for x in extra)) == 138
    for a in extra:
        if a["id"] in ["25-141748", "25-52575"]:
            assert any(
                s == "Recharge" and re.search(p, a["objet"].lower()) for s, p in FILTRES
            )
    assert {
        x["id"]
        for x in extra
        if x["procedure"] == "40442424-056b-4c5b-bddc-3441a766b21a"
    } == {"25-141748", "25-52575"}


def test_sql(tmp_path):
    produire(tmp_path)
    v = tmp_path / "v3"
    idx = json.loads((v / "index.json").read_bytes())
    with sqlite3.connect(v / "frontiere.sqlite") as conn:
        assert conn.execute("pragma integrity_check").fetchone() == ("ok",)
        for k, m in idx["tables"].items():
            raw = (v / m["fichier"]).read_bytes()
            assert sha256(raw).hexdigest() == m["sha256"]
            assert list(conn.execute(f"select * from {k} order by rowid")) == [
                tuple(r.values()) for r in json.loads(raw)
            ]
        assert conn.execute(
            "select count(*) from cohorte join apres365 using(id) where premier='inconnu'"
        ).fetchone() == (9,)
        assert conn.execute(
            "select count(*) from realisations where restauration='identique'"
        ).fetchone() == (10,)
