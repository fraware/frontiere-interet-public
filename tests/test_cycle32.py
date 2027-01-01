from fractions import Fraction
from itertools import product
from pathlib import Path
import json, shutil, subprocess
import pytest
from scripts.continuite32 import bornes, delais, analyse, lire, DOSSIER
from scripts.conservation32 import restaurer
from scripts.essais32 import D, postes
from scripts.veille32 import bilan, synthese, choix


def verifier(n, t):
    assert [{k: str(v) for k, v in x.items()} for x in t] == lire(n + "32.csv")


def test_bornes():
    for s, h, u, e in product(range(5), range(5), range(5), range(3)):
        for delta in [0, Fraction(1, 4), 1]:
            possibles = [
                x + y
                for x in range(s + h + 1)
                for y in range(u + 1)
                if abs(x - s) <= e
                and (not (s + h) * u or abs(y * (s + h) - s * u) <= delta * (s + h) * u)
            ]
            if possibles:
                assert bornes(s, h, u, delta, e) == (min(possibles), max(possibles))
            else:
                with pytest.raises(ValueError):
                    bornes(s, h, u, delta, e)
    with pytest.raises(ValueError):
        bornes(-1, 1, 1)


def test_relecture(tmp_path):
    restaurer(tmp_path)
    with pytest.raises(FileExistsError):
        restaurer(tmp_path)
    a, b = analyse(tmp_path)
    verifier("retards", a)
    verifier("disponibilite", b)
    for x in b:
        assert x["service"] + x["hors"] + x["inconnu"] == x["parc"]
        assert x["service"] <= x["bas"] <= x["haut"] <= x["parc"] - x["hors"]
    t = list(delais())
    verifier("delais", t)
    assert len({x["point"] for x in t}) == 888
    assert min(x["min_s"] for x in t) == 3842
    assert sum(x["max_s"] < 86400 for x in t) == 269
    assert all(
        x["avance"] == x["recul"] == 0
        for x in a
        if x["reseau"] in {"FRS77", "FRY03", "FRSIP", "FRS95"}
    )


@pytest.mark.parametrize("fichier", ["essais.json", "replication.json"])
def test_composants(fichier):
    r = json.loads((D / fichier).read_bytes())
    apps = {x["id"]: x["sha256"] for x in lire("reprise19.csv")}
    assert len(r) == len(apps) == 3
    assert len({x["archive_ressources"] for v in r.values() for x in v}) == 1
    assert {v[0]["application"] for v in r.values()} == set(apps)
    for v in r.values():
        assert [x["mode"] for x in v] == [
            "temoin",
            "rupture_A",
            "rupture_B",
            "rupture_AB",
            "version_A",
            "version_B",
            "versions_AB",
        ]
        for x in v:
            assert x["application"] == v[0]["application"]
            if x["mode"].startswith("rupture"):
                assert x["code"] == "ENOTCACHED"
            else:
                assert x["code"] == 0 and x["archive"] == apps[x["application"]]
                assert x["versions"] == [
                    "3.1.5" if "A" in x["mode"] else "3.1.3",
                    "2.0.0" if "B" in x["mode"] else "2.1.0",
                ]
    e = json.loads((D / "ensemble.json").read_bytes())
    assert len(e) == 3 and {x["application"] for x in e} == set(apps)
    assert all(x["code"] == "ENOTCACHED" and x["mode"] == "rupture_AB" for x in e)
    assert min(x["fin_ns"] for x in e) - max(x["debut_ns"] for x in e) > 5e9
    t = lire("communs32.csv")
    assert (
        len({x["empreinte"] for x in t}) == 33 and len({x["compte"] for x in t}) == 18
    )
    assert {x["distribution"] for x in t} == {"registry.npmjs.org"}


def test_postes():
    verifier("postes", postes())
    a, b = [json.loads((D / (k + ".json")).read_bytes()) for k in ("local", "distant")]
    assert a["reseaux"] == b["reseaux"] and len(a["reseaux"]) == 5


def test_depenses():
    t = lire("ventilation32.csv")
    assert len(t) == 8
    for r in t:
        assert int(r["initial_ht_centimes"]) + int(r["variation_ht_centimes"]) == int(
            r["final_ht_centimes"]
        )
        assert not any(r[k] for k in ("facture", "mandat_emis", "reglement"))
    assert [sum(int(r[k]) for r in t) for k in list(t[0])[1:5]] == [
        958872781,
        17397995,
        976270776,
        1171524931,
    ]
    m = {
        x["numero"]: x["centimes"]
        for x in lire("modifications32.csv")
        if x["edition"] == "decp-2026.json"
    }
    assert len(m) == 15 and int(m["7"]) - int(m["5"]) == 17397995
    assert len(lire("soustraitance32.csv")) == 36
    r = lire("reglements32.csv")
    assert (
        len(r) == 7
        and r[0]["piece"] == "240102432"
        and r[0]["regle_centimes"] == "1782400"
    )
    assert 933905 - sum(int(x["regle_centimes"]) for x in r[2:4]) == 1
    assert 145924 - sum(int(x["regle_centimes"]) for x in r[4:]) == 2575
    assert (
        len([x for x in lire("bourg32.csv") if x["notification"].startswith("2019")])
        == 25
    )


def test_veille():
    verifier("seuils", synthese())
    verifier("decisions", [x for x in bilan() if x["strategie"] == "sélective"])
    assert choix(3, 1, 3, 1, 1, 5)[0] == "abstention"
    with pytest.raises(ValueError):
        choix(3, 1, 3, 2, 1, 5)
    for x in synthese():
        assert x["evenements"] * x["gain"] - x["depense"] == x["net"]


@pytest.mark.skipif(not shutil.which("node"), reason="Node absent")
def test_decisions():
    subprocess.run(
        ["node", str(Path(__file__).with_name("decisions32.cjs"))], check=True
    )


def test_minimax():
    from scripts.estimation32 import estimations

    t = list(estimations(lire("disponibilite32.csv")))
    verifier("estimation", t)
    (a,) = [r for r in t if r["heures"] == 1 and r["ecart"] == 100 and not r["erreurs"]]
    assert (a["bas"], a["haut"]) == (307, 5154)
    for r in t:
        assert r["decision"] == "indéterminé"
        assert (
            abs(r["minimax_pct"] - r["rayon_points"] - 100 * r["bas"] / 5179) < 1.1e-6
        )
