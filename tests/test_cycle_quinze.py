from scripts.registre15 import classer, corpus, lire
from scripts.attributions15 import extraction
from scripts.edition15 import produire
from scripts.formulaires15 import nationaux
from hashlib import sha256
from collections import Counter
import json, sqlite3
import pytest


def test_classement():
    r = lire("lecture15.csv")
    assert len(r) == len({x["id"] for x in r}) == 1336
    for x, y in zip(corpus(), r[:1198], strict=True):
        assert (x["id"], *classer(x)) == (y["id"], y["classe"], y["motif"])
    assert {
        x["id"] for x in r if x["classe"] == "écarté" and x["secteur"] == "Recharge"
    } == {"23-148744", "24-18050", "24-88201", "24-110891"}
    assert Counter(x["classe"] for x in r[:796]) == {
        "signal": 581,
        "mixte": 28,
        "écarté": 74,
        "connexe": 111,
        "à préciser": 2,
    }


def test_references():
    def ref(v):
        return {"cbc:ID": v}

    res = {
        "efac:LotResult": dict(
            ref("R"),
            **{
                "cbc:TenderResultCode": "selec-w",
                "efac:LotTender": ref("T"),
                "efac:SettledContract": ref("C"),
                "efac:TenderLot": ref("L"),
            },
        ),
        "efac:SettledContract": dict(
            ref("C"), **{"efac:LotTender": [ref("T"), ref("autre")]}
        ),
        "efac:LotTender": dict(
            ref("T"), **{"efac:TenderLot": ref("L"), "efac:TenderingParty": ref("P")}
        ),
        "efac:TenderingParty": dict(ref("P"), **{"efac:Tenderer": ref("O")}),
    }
    ee = {
        "efac:NoticeResult": res,
        "efac:Organizations": {
            "efac:Organization": {
                "efac:Company": {
                    "cac:PartyIdentification": ref("O"),
                    "cac:PartyName": {"cbc:Name": "Exemple"},
                }
            }
        },
    }

    def go():
        doc = {
            "EFORMS": {
                "ContractAwardNotice": {
                    "ext:UBLExtensions": {
                        "ext:UBLExtension": {
                            "ext:ExtensionContent": {"efext:EformsExtension": ee}
                        }
                    }
                }
            }
        }
        return list(
            extraction(
                dict(donnees=json.dumps(doc), idweb="test", contractfolderid="u")
            )
        )

    assert [r["titulaires"] for r in go()] == ["Exemple"]
    res["efac:LotTender"]["efac:TenderLot"] = ref("autre")
    assert go()[0]["lecture"] == "incomplet" and not go()[0]["titulaires"]
    res["efac:LotResult"]["cbc:TenderResultCode"] = "clos-nw"
    assert go()[0]["lecture"] == "sans attribution" and not go()[0]["titulaires"]


def test_lecture_sur_texte():
    d = dict(
        idweb="test",
        url_avis="x",
        donnees=json.dumps(
            {"FNSimple": {"attribution": {"attributionMarche": "Entreprise A"}}}
        ),
    )
    with pytest.raises(ValueError):
        list(nationaux(d, {"test": "Entreprise B"}))


def test_couverture():
    a = lire("attributions15.csv")
    b = lire("formulaires15.csv")
    assert len(a) == 652 and len(b) == 179
    assert len({x["avis"] for x in a} | {x["avis"] for x in b}) == 395
    assert Counter(x["lecture"] for x in a) == {
        "liens explicites": 602,
        "sans attribution": 43,
        "incomplet": 7,
    }
    assert all(not x["titulaires"] for x in a if x["lecture"] != "liens explicites")
    assert all(
        x["lot"] and x["contrat"] and x["offre"] and x["groupement"] and x["titulaires"]
        for x in a
        if x["lecture"] == "liens explicites"
    )
    assert len(lire("actes15.csv")) == 14 and len(lire("pdf15.csv")) == 67
    assert len(lire("technique15.csv")) == 10
    assert [x["titulaires"] for x in a if x["avis"] == "26-109580"] == ["", "HIMYDATA"]
    assert [x["titulaires"] for x in b if x["avis"] == "26-75862"] == [
        "",
        "SUNZIL OCEAN INDIEN SAS",
    ]
    assert sum(bool(r["resultats"]) for r in lire("calendrier15.csv")) == 42


def test_edition(tmp_path):
    produire(tmp_path)
    v = tmp_path / "v4"
    idx = json.loads((v / "index.json").read_bytes())
    with sqlite3.connect(v / "frontiere.sqlite") as db:
        for nom, m in idx["tables"].items():
            raw = (v / m["fichier"]).read_bytes()
            assert sha256(raw).hexdigest() == m["sha256"]
            assert list(db.execute(f"select * from {nom} order by rowid")) == [
                tuple(r.values()) for r in json.loads(raw)
            ]
        assert db.execute(
            "select lecture,count(*) from decisions group by lecture order by lecture"
        ).fetchall() == [
            ("incomplet", 7),
            ("liens explicites", 553),
            ("sans attribution", 43),
        ]
        assert db.execute("select sum(publications) from consultations").fetchone() == (
            562,
        )
    with pytest.raises(FileExistsError):
        produire(tmp_path)


def test_tableau_etude():
    from scripts.echantillons import DOSSIER

    rows = lire("lecture15.csv")[:1198]
    etude = (DOSSIER / "ETUDE_15.md").read_text()
    for y in range(2023, 2026):
        a = [
            r for r in rows if r["stade"] == "consultation" and r["exercice"] == str(y)
        ]
        b = Counter(r["classe"] for r in a)
        n = len({r["groupe"] for r in a if r["classe"] == "signal"})
        line = [
            f"{y}–{y+1}",
            len(a),
            b["signal"],
            n,
            b["connexe"],
            b["mixte"],
            b["écarté"],
            b["à préciser"],
        ]
        assert "| " + " | ".join(map(str, line)) + " |" in etude
    assert sum(r["stade"] == "consultation" for r in rows) == 758
