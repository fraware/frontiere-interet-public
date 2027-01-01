import json, shutil, subprocess
from datetime import date
from pathlib import Path
import pytest
from scripts.technique30 import D, selection, lectures, parc, lire, DOSSIER
from scripts.seuils30 import calcul, decisions
from scripts.cohortes30 import flux, sondes
from scripts.sondes30 import episodes
from scripts.proposition30 import preparer


def egal(n, t):
    assert [{k: str(v) for k, v in x.items()} for x in t] == lire(n + "30.csv")


def test_selection():
    t = list(selection(lectures(), parc(DOSSIER / "etats22.csv")))
    egal("selection", t)
    r = [a for a in t if a["minutes"] == 60]
    assert [sum(a["eligibles"] for a in r[j : j + 6]) for j in range(0, len(r), 6)] == [
        13,
        26,
        10,
        18,
    ]
    assert (
        sum(
            a["parc"]
            for a in r[:6]
            if not any(x["eligibles"] for x in r if x["reseau"] == a["reseau"])
        )
        == 2586
    )


def test_gel(tmp_path):
    t = calcul(tmp_path, date(2027, 1, 1))
    egal("seuils", t)
    assert len(t) == 1017 and all(x["net"] == "" for x in t)
    assert (
        sum(x["alerte"] for x in t if x["cout"] == 20 and x["modele"] == "probabilite")
        == 67
    )
    x = dict(lire("registre26.csv")[0], probabilite="0.02")
    for y in [0, 1]:
        a = list(
            decisions([x], [dict(siren=x["siren"], statut="évaluable", observe=y)])
        )
        assert a[3]["alerte"] == 0 and a[0]["net"] == 1000 * y - 10


def test_comptes():
    t = lire("repas30.csv")
    assert len({x["commune"] for x in t}) == 10
    for x in t:
        if x["repas"]:
            assert round(int(x["charges_centimes"]) / int(x["repas"])) == int(
                x["centimes"]
            )
    for a, b in zip(lire("actes29.csv"), lire("actes30.csv"), strict=True):
        assert a["commune"] == b["commune"] and a["total"] == b["total_ht_centimes"]
        assert int(b["variation_ht_centimes"]) - sum(
            json.loads(a["variations"])
        ) == int(a["ecart"])
    egal("flux", flux())
    assert sum(a["ecart"] for a in flux()) == 1
    assert sum(bool(a["numero"]) for a in lire("listes30.csv")) == 8
    assert len({x["avis"] for x in lire("avis30.csv")}) == 8


def test_sondes():
    egal("sondes", sondes())
    t = [
        dict(
            service="a",
            debut=f"2027-01-01T0{i}:00:00Z",
            fin=f"2027-01-01T0{i}:00:02Z",
            etat="réussite" if i in (0, 3) else "erreur serveur concordante",
        )
        for i in range(4)
    ]
    (e,) = episodes(t)
    assert (e["minimum_s"], e["maximum_s"]) == (3598, 10802)
    assert next(episodes(t[:-1]))["maximum_s"] is None


def test_composants():
    r = json.loads((D / "composants.json").read_text())
    assert len(r) == 3
    for t in r.values():
        u = {x["mode"]: x for x in t}
        assert u["temoin"]["etat"] == u["secours"]["etat"] == "succès"
        assert u["retrait"]["etat"] != "succès"
        assert u["secours"]["application"] != u["secours"]["donneur"]
    assert len(lire("verrous30.csv")) == 3295


def test_credits():
    if not shutil.which("node"):
        pytest.skip("Node absent")
    subprocess.run(["node", str(Path(__file__).with_name("credits30.cjs"))], check=True)


def test_proposition(tmp_path, monkeypatch):
    d = tmp_path / "git"
    d.mkdir()
    monkeypatch.chdir(d)

    def git(*args):
        subprocess.run(["git", *args], check=True)

    git("init", "-q")
    git(
        "-c",
        "user.name=test",
        "-c",
        "user.email=test@example.org",
        "commit",
        "--allow-empty",
        "-qm",
        "base",
    )
    Path("docs").mkdir()
    Path("README.md").write_text("lecture")
    Path("docs/INGESTION_COG_V1.md").write_text("contrôle")
    p = Path("interdit")
    p.write_text("non")
    with pytest.raises((ValueError, SystemExit, RuntimeError)):
        preparer("referentiel", tmp_path / "refus")
    p.unlink()
    preparer("referentiel", tmp_path / "sortie")
    git("reset", "--hard", "-q")
    git("apply", str(tmp_path / "sortie/releve.patch"))
    assert Path("README.md").read_text() == "lecture"


def test_heures():
    t = lire("heures30.csv")
    assert len({(a["heure"], a["reseau"]) for a in t}) == 240
    assert sum(a["etat"] == "lecture" for a in t) == 54
    assert sum(int(a["recents"]) for a in t if a["recents"]) == 1980
    assert all((a["recents"] == "") == (a["etat"] == "absent") for a in t)
    z = lire("liaisons30.csv")
    assert len(z) == 6 and sum(bool(a["attribution"]) for a in z) == 2
    assert all(a["reconduction_effective"] == "inconnue" for a in z)
