import json, shutil, subprocess
from pathlib import Path
import pytest
from scripts.essais31 import charger, controles, reprise
from scripts.transmission31 import bilan, lire, DOSSIER
from scripts.temporalite31 import fronts
from scripts.depenses31 import decomposer
from scripts.delais31 import delais
from scripts.valeur31 import gains
from scripts.integration31 import integrer
from scripts.proposition30 import preparer
from scripts.historique31 import historique


def verifier(n, t):
    assert [{k: str(v) for k, v in x.items()} for x in t] == lire(n + "31.csv")


def test_source():
    t = lire("points31.csv")
    assert len({x["point"] for x in t}) == len(t) == 9217
    assert sum(int(x["cohorte"]) for x in t) == 5179
    cible = [
        x
        for x in t
        if x["point"][:5] in {"FRS77", "FRY03", "FRSIP", "FRS95"} and x["origine2"]
    ]
    assert len(cible) == 2823
    assert all(
        x["accord1"] == x["accord2"] == "1"
        and x["origine"] == x["origine2"]
        and x["etat"] == "en_service"
        for x in cible
    )
    verifier("bornes", bilan(t))
    verifier("fronts", fronts())
    z = lire("temoins31.csv")
    assert sum(int(x["points"]) for x in z) == 94657
    assert (
        sum(
            int(x["apres_13h"])
            for x in z
            if x["zone"] == "IDF" and x["meme_operateur"] == "1"
        )
        == 0
    )


def test_reprise():
    d = charger("essais")
    t = list(reprise(d))
    verifier("essais", t)
    assert len({x["integrite"] for x in t}) == 18
    assert sum(a["commun"] for a in t) == 9
    assert all(a["retrait"] == "ENOTCACHED" and a["secours"] == "succès" for a in t)
    next(iter(d.values()))[1]["octets"] = 0
    with pytest.raises(ValueError):
        list(reprise(d))


def test_sondes(tmp_path):
    verifier("sondes", controles())
    f = tmp_path / "rapprochement.json"
    f.write_text(json.dumps([x for x in controles() if x["groupe"] == "distant"]))
    assert historique(tmp_path)["episodes"] == []
    (tmp_path / "bis").mkdir()
    shutil.copy(f, tmp_path / "bis")
    with pytest.raises(ValueError):
        historique(tmp_path)


def test_decisions():
    t = list(gains(lire("rares27.csv")))
    verifier("gains", t)
    assert all(x["net"] == 1000 * x["detectes"] - x["cout"] * x["alertes"] for x in t)
    for x in t:
        if x["annee"] == "ensemble":
            assert x["net"] == sum(
                y["net"]
                for y in t
                if y["annee"] != "ensemble"
                and (x["methode"], x["cout"]) == (y["methode"], y["cout"])
            )


def test_comptes():
    verifier("charges", decomposer())
    verifier("delais", delais())
    assert sum(int(x["centimes"]) for x in lire("operation31.csv")) == 1250497000
    assert (
        sum(
            int(x["centimes"])
            for x in lire("operation31.csv")
            if x["statut"] == "réalisé"
        )
        == 1195535556
    )
    assert all(not x["prise_de_poste"] for x in delais())
    assert len({x["sha256"] for x in lire("attributions31.csv")}) == 3


def test_integration(tmp_path, monkeypatch):
    repo = tmp_path / "projet"
    repo.mkdir()
    monkeypatch.chdir(repo)

    def git(*args):
        return subprocess.check_output(["git", *args]).decode().strip()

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
    Path("README.md").write_text("observation")
    d = tmp_path / "proposition"
    preparer("referentiel", d)
    cible = git("write-tree")
    git("reset", "--hard", "-q")
    assert integrer("referentiel", d)["arbre"] == cible
    assert git("status", "--porcelain") == ""
    (d / "releve.patch").write_text("altéré")
    with pytest.raises(ValueError):
        integrer("referentiel", d)


def test_tresorerie():
    if not shutil.which("node"):
        pytest.skip("Node absent")
    subprocess.run(
        ["node", str(Path(__file__).with_name("tresorerie31.cjs"))], check=True
    )
