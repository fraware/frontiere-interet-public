import base64, gzip, hashlib, json, shutil, subprocess
from pathlib import Path
import pytest
from scripts.campagne34 import DEBUT, PAS, IDS, FLUX, analyser, index
from scripts.echantillons import DOSSIER, lire
from scripts.composants34 import convertir
from scripts.mesures34 import comparer


def test_observation():
    assert index(DEBUT, DEBUT + PAS) == None
    assert index(DEBUT, DEBUT) == 0
    assert index(DEBUT + PAS * 672, DEBUT + PAS * 672) == None
    with pytest.raises(ValueError):
        index(DEBUT, DEBUT - PAS)


def test_campagne(tmp_path):
    k = sorted(IDS)[0]
    for i in [*range(96), 0, 99, -1]:
        p = tmp_path / str(i)
        if p.exists():
            p = tmp_path / "bis"
        p.mkdir()
        date = (DEBUT + PAS * i).isoformat()
        with gzip.open(p / "paire.json.gz", "wt") as f:
            json.dump(
                [
                    dict(
                        flux=x,
                        source=s,
                        debut=date,
                        fin=date,
                        points={k: [date, "test"]},
                    )
                    for x, s in FLUX.items()
                ],
                f,
            )
    x = analyser(tmp_path, DEBUT + 98 * PAS)
    assert (x["doubles"], x["hors"], x["echecs"]) == (1, 2, 0)
    assert x["jours"][0]["complet"] and x["jours"][1]["manquants"] == 2
    assert (
        len(x["progressions"]) == 190 and sum(j["restants"] for j in x["jours"]) == 574
    )


def test_verrou(tmp_path):
    p = tmp_path / "package-lock.json"
    h = hashlib.sha512(b"abc")
    val = dict(
        version="1",
        resolved="https://example.org/a",
        integrity="sha512-" + base64.b64encode(h.digest()).decode(),
    )
    p.write_text(json.dumps(dict(packages={"x": val})))
    assert convertir(p, tmp_path) == (1, ["x"])
    val["resolved"] = (tmp_path / (h.hexdigest() + ".tgz")).as_uri()
    assert json.loads(p.read_bytes())["packages"]["x"] == val


def test_contrats():
    a = lire("examens34.csv")
    b = lire("liaisons34.csv")
    assert len(a) == 20 and len(b) == 8
    assert {x["dossier"] for x in a} == {x["dossier"] for x in lire("justice33.csv")}
    assert len({(x["edition"], x["rang"]) for x in b}) == 8
    assert sorted(sum(x["dossier"] == y["dossier"] for y in b) for x in a) == [
        0
    ] * 16 + [1, 1, 2, 4]
    assert {x["dossier"] for x in a if x["niveau"] == "direct"} == {
        "2514863",
        "2502490",
    }
    t = lire("registre34.csv")
    assert len(t) == len(set(x["cle"] for x in t)) == 54
    us = [x for x in t if x["pays"] == "US"]
    assert (
        len(us) == 34
        and sum(int(x["lignes"]) for x in us) == 263
        and sum(int(x["centimes"]) for x in us) == 6817856617
    )


def test_mesures():
    t = lire("sessions34.csv")
    assert len({x["session"] for x in t}) == 12 and len({x["point"] for x in t}) == 4
    assert (
        sum(int(x["lignes"]) for x in t) == 83049
        and sum(int(x["horodatages_repetes"]) for x in t) == 27
    )
    assert sum(float(x["dernier_kwh"]) == 0 for x in t) == 9 and all(
        x["preuve"] == "1" for x in t
    )
    a = list(comparer(DOSSIER))
    assert len(a) == 6 and [x["etat"] for x in a] == [
        x["etat"] for x in lire("postes34.csv")
    ]
    for x in range(0, 20, 5):
        v = lire("visibilite34.csv")[x : x + 5]
        assert sum(int(r["points"]) for r in v) == 3484


def test_reprises():
    t = [
        json.loads(p.read_bytes())
        for p in (DOSSIER / "observations34").glob("16*.json")
    ]
    assert len(t) == 3 and len({x["ressources"] for pair in t for x in pair}) == 1
    assert all(
        a["code"] == "ENOTCACHED"
        and b["code"] == 0
        and a["application"] == b["application"]
        for a, b in t
    )
    assert {b["id"]: b["archive"] for a, b in t} == {
        x["id"]: x["sha256"] for x in lire("reprise19.csv")
    }
    s = lire("familles34.csv")
    assert (
        len(s) == 10
        and sum(int(x["essais"]) for x in s) == 65
        and sum(int(x["divergences"]) for x in s) == 7
    )


def test_prix():
    assert len(lire("enseignes34.csv")) == 22
    assert sum(bool(x["titulaire"]) for x in lire("enseignes34.csv")) == 11
    t = lire("activites34.csv")
    assert len(t) == 15 and all(
        abs(
            float(x["brut_procedure_euros"])
            - 35112 * int(x["jours_agent_UE"]) / int(x["jours_annuels_hypothese"])
        )
        < 0.0051
        for x in t
    )


@pytest.mark.skipif(not shutil.which("node"), reason="Node absent")
def test_choix():
    assert (
        subprocess.check_output(
            ["node", str(Path(__file__).with_name("capacite34.cjs"))]
        ).strip()
        == b"1440"
    )


def test_controle_temporaire():
    from scripts.auditer_fraicheur_veille import (
        lire_politique,
        produire_bilan,
        POLITIQUE,
        RACINE,
    )

    procedures = [
        x
        for x in lire_politique(RACINE / POLITIQUE)["procedures"]
        if x["fichier"] in ("campagne34.yml", "bilan34.yml")
    ]
    for heure, attendu in [
        (0, []),
        (1, ["campagne34.yml"]),
        (167, ["campagne34.yml"]),
        (168, []),
        (172, ["bilan34.yml"]),
        (192, []),
    ]:
        appels = []

        def interroger(repo, fichier):
            appels.append(fichier)
            return {"workflow_runs": []}

        bilan = produire_bilan(
            RACINE,
            dict(collectes=[], procedures=procedures),
            DEBUT + 4 * PAS * heure,
            repertoire="fraware/frontiere-interet-public",
            interroger=interroger,
        )
        assert appels == attendu and bilan["statuts"]["attention"] == len(attendu)
