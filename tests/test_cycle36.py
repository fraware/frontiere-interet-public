import gzip, json, shutil, subprocess
from collections import Counter
from datetime import timedelta
import pytest
from scripts import fenetres35 as f
from scripts.distribution36 import distribution
from scripts.echantillons import DOSSIER, lire
from scripts.edition36 import page
from scripts.autonomie36 import cle, controle
from scripts.verifier36 import sql


def test_sept_jours_simules(tmp_path, monkeypatch):
    parc = {next(x for x in f.IDS if x.startswith(g)) for g in f.GROUPES}
    monkeypatch.setattr(f, "IDS", parc)
    for i in range(672):
        t = f.DEBUT + i * f.PAS
        date = t.isoformat()
        end = (t + timedelta(seconds=30)).isoformat()
        a = [
            dict(
                flux=k,
                source=u,
                debut=date,
                fin=date,
                points={p: [date, "libre"] for p in parc},
            )
            for k, u in f.FLUX.items()
        ]
        a[1]["fin"] = end
        d = tmp_path / str(i)
        d.mkdir()
        (d / "paire.json.gz").write_bytes(gzip.compress(json.dumps(a).encode()))
    t = f.analyser(tmp_path, f.DEBUT + 672 * f.PAS)
    for x in distribution(t):
        assert x["jours_avec_signal"] == x["jours_complets"] == 7
        assert x["evenements"] == 665 and x["ecartes"] == 6
        assert x["mediane_inferieure_s"][0] == 42300
        assert x["cumul_par_quart"][-1]["minimum"] == 665
        assert all(q["minimum"] <= q["maximum"] for q in x["cumul_par_quart"])
    t["jours"][2]["complet"] = False
    assert next(distribution(t))["evenements"] == 570
    t["jours"] = []
    assert next(distribution(t))["mediane_inferieure_s"] is None


def test_filtre():
    def ligne(a, b, w):
        return [
            "T",
            "borne",
            "1",
            "2026-01-01T00:00:%02d+00:00" % a,
            "2026-01-01T00:00:%02d+00:00" % b,
            b - a,
            w,
            "x",
            0,
        ]

    assert sql(
        [
            ligne(0, 20, 20),
            ligne(3, 5, 4),
            ligne(6, 7, 3),
            ligne(20, 25, 5),
            ligne(20, 25, 5),
            ligne(25, 27, 0),
        ]
    ) == [("T", "borne", "1", 1, 5)]


@pytest.mark.parametrize(
    "nom,attendu",
    [
        ("Bélib", (6743, 5779, 49261363, 334)),
        ("SAP travail", (24466, 24356, 565679478, 55)),
    ],
)
def test_energie(nom, attendu):
    t = [r for r in lire("energie36.csv") if r["reseau"] == nom]
    assert all(
        int(x["lignes"])
        == sum(
            int(x[k])
            for k in (
                "incomplet",
                "incoherent",
                "double",
                "nul",
                "chevauchement",
                "conserve",
            )
        )
        for x in t
    )
    assert (
        *[sum(int(x[k]) for x in t) for k in ["lignes", "conserve", "wh"]],
        sum(int(x["conserve"]) > 0 for x in t),
    ) == attendu
    a = lire("temoin36.csv")
    assert len({x["session"] for x in a}) == 30 and len({x["borne"] for x in a}) == 10
    assert all(
        int(x["courant_positif"]) > 0
        and float(x["kwh"]) > 0
        and int(x["couples"]) >= int(x["actives"])
        for x in a
    )


def test_traces():
    t = lire("reprises36.csv")
    assert len({(x["id"], x["architecture"], x["variante"]) for x in t}) == 12
    assert all(x["code"] == "0" and float(x["installation_s"]) > 0 for x in t)
    assert Counter(x["etat"] for x in lire("postes36.csv")) == {
        "réussite": 6,
        "discordance": 3,
    }
    assert len(lire("pieces36.csv")) == 128


def test_comptes():
    assert [int(r["ecart_centimes"]) for r in lire("ecarts36.csv")] == [
        6034460,
        301723,
        2575,
        399600,
    ]
    assert [r["variation"] for r in lire("touraine36.csv")] == [
        "",
        "",
        "",
        "27614.79",
        "-92065.38",
        "",
    ]
    assert [r["somme_carres"] for r in lire("concentration36.csv")] == [
        "17",
        "35",
        "73",
        "33",
        "35",
        "33",
    ]
    assert len(lire("instruction36.csv")) == 15


def test_integrite(tmp_path):
    p = tmp_path / "vide"
    p.write_bytes(b"")
    with pytest.raises(ValueError):
        controle(p, "sha512", "0000")
    with pytest.raises(ValueError):
        cle("sha512-YQ==")


@pytest.mark.skipif(not shutil.which("node"), reason="Node absent")
def test_outil():
    assert page() == (DOSSIER / "arbitrage36.html").read_text()
    assert (
        subprocess.check_output(["node", "tests/reserve36.cjs"], text=True).strip()
        == "6480"
    )


def test_plafonds():
    from scripts.puissance36 import puissance

    t = lire("puissance36.csv")
    assert [int(r["au_dessus"]) for r in t] == [10, 1, 1, 0, 0, 0]
    assert sum(int(r["retenues"]) for r in t if r["marge_pct"] == "0") == 30125
    a = [
        (
            n,
            "p",
            "1",
            "2024-01-01T10:00:00+00:00",
            "2024-01-01T11:00:00+00:00",
            "3600",
            w,
            "f",
            0,
        )
        for n, w in [("Bélib", 22001), ("SAP travail", 150000)]
    ]
    assert [r["au_dessus"] for r in puissance(a)] == [1, 0, 0, 0, 0, 0]
