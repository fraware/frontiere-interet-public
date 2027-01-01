import gzip, json, hashlib, subprocess, shutil
from collections import Counter
from datetime import datetime
from statistics import median
import pytest
from scripts.echantillons import DOSSIER, lire
from scripts.fenetres35 import analyser, DEBUT, PAS, GROUPES, FLUX, IDS
from scripts.mesures35 import technique, reseaux, sessions


def test_quarts(tmp_path):
    g = GROUPES[0]
    parc = sorted(i for i in IDS if i.startswith(g))

    def ajouter(k, i, part=1, erreur=False):
        t = (DEBUT + i * PAS).isoformat()
        pair = [
            dict(
                flux=f,
                source=u,
                debut=t,
                fin=t,
                points={p: [t, "libre"] for p in parc[::part]},
            )
            for f, u in FLUX.items()
        ]
        if erreur:
            pair[0]["erreur"] = "absent"
        d = tmp_path / k
        d.mkdir()
        (d / "paire.json.gz").write_bytes(gzip.compress(json.dumps(pair).encode()))

    ajouter("a", 0)
    ajouter("b", 0)
    ajouter("c", 1, erreur=True)
    ajouter("d", 2)
    ajouter("e", 3, 2)
    ajouter("f", 672)
    assert not analyser(tmp_path, DEBUT + PAS)["fenetres"]
    r = analyser(tmp_path, DEBUT + 672 * PAS)
    assert (r["hors"], r["echecs"], r["doubles"]) == (1, 1, 1)
    assert sum(x["manquants"] for x in r["jours"]) == 669
    assert [x["seuils_pct"] for x in r["fenetres"]] == [[25, 50, 75]] * 2 + [[], []]
    assert r["fenetres"][0]["quarts_ecoules"] == 2
    assert r["fenetres"][0]["secondes"] == 1800


def test_paris():
    t = lire("belib35.csv")
    assert Counter(r["variation"] for r in t) == {
        "initial": 2119,
        "avance": 178,
        "conflit": 1,
        "répétition": 1940,
    }
    for i, totaux in enumerate([(459, 1888, 191, 806), (468, 1889, 77, 890)], 1):
        a = [r for r in t if int(r["vague"]) == i]
        assert len(a) == len({r["local"] for r in a}) == 2119
        assert len({r["itinerance"] for r in a if r["itinerance"]}) == 1976
        assert sum(bool(r["instant_amont"]) for r in a) == 1926
        b = [
            r
            for r in a
            if r["statut"] in ("Disponible", "Occupé (en charge)")
            and r["occupation"] in ("libre", "occupe")
        ]
        c = [
            r
            for r in b
            if abs(
                datetime.fromisoformat(r["instant"])
                - datetime.fromisoformat(r["instant_amont"])
            )
            <= PAS / 900
        ]

        def ecarts(lignes):
            return sum(
                (r["statut"] == "Disponible") != (r["occupation"] == "libre")
                for r in lignes
            )

        assert not ecarts(c)
        assert (
            sum(r["statut"] == "Occupé (en charge)" for r in a),
            len(b),
            ecarts(b),
            len(c),
        ) == totaux


@pytest.mark.parametrize(
    "nom,f", [("alignement", sessions), ("reprises", technique), ("postes", reseaux)]
)
def test_reproduction(nom, f):
    assert lire(nom + "35.csv") == [{k: str(v) for k, v in x.items()} for x in f()]


def test_traces():
    p = lire("pieces35.csv")
    assert len({x["piece"] for x in p}) == len(p) == 330
    for x in p:
        if x["piece"].startswith("observations35/"):
            assert (
                hashlib.sha256((DOSSIER / x["piece"]).read_bytes()).hexdigest()
                == x["sha256"]
            )
    assert Counter(x["architecture"] for x in technique()) == {"arm64": 3, "x64": 3}
    assert [
        sum(int(x[k]) for x in lire("interfaces35.csv"))
        for k in ["anciens", "nouveaux", "divergences"]
    ] == [65, 28, 0]
    assert (
        round(median(float(r["secondes"]) for r in lire("instruction35.csv")), 4)
        == 3.3852
    )
    for r in lire("identites35.csv"):
        if r["siret_etablissement"]:
            assert r["siret_etablissement"][:9] == r["siren_candidat"]


def test_pieces():
    assert Counter(x["niveau"] for x in lire("examens35.csv")) == {
        "ouvert": 15,
        "probable avec écart": 1,
    }
    t = lire("montants35.csv")
    assert (
        [int(r["a_centimes"]) - int(r["b_centimes"]) for r in t]
        == [int(r["ecart_centimes"]) for r in t]
        == [399600, 1, 0, 2575, 6034460, 0, 0, 0]
    )
    assert len(lire("chaines35.csv")) == 20


@pytest.mark.skipif(not shutil.which("node"), reason="Node absent")
def test_decision():
    assert (
        subprocess.check_output(["node", "tests/risques35.cjs"], text=True).strip()
        == "4608"
    )
