"""Contrôles structurels hors réseau des fichiers annuels et instruments embarqués."""

from collections import Counter
import csv
from io import StringIO
from scripts.annee import DOSSIER, regrouper, parcourir
from scripts.outils_locaux import SITE, page
from scripts.paires_achats import apparier
from scripts.repertoire import produire


def lire(nom):
    with (DOSSIER / nom).open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def test_archives():
    mois, lignes = parcourir()
    assert len(mois) == 12 and sum(mois.values()) == 123808
    avis = lire("avis_annuels.csv")
    assert len(lignes) == len(avis) == 402
    for original, r in zip(lignes, avis, strict=True):
        assert original["id"] == r["id"]
        assert original["date_parution"] == r["date"]
        assert original["secteur"] == r["secteur"]
        assert " ".join(original["objet"].split()) == r["objet"]
        assert len(bytes.fromhex(r["sha256"])) == 32


def test_liens():
    avis = lire("avis_annuels.csv")
    attendus = {r["id"]: (r.pop("groupe"), r.pop("avis_resultats")) for r in avis}
    assert len(regrouper(avis)) == 276
    assert Counter(r["classement"] for r in avis) == {
        "retenu": 373,
        "écarté": 25,
        "indécis": 4,
    }
    d = {r["id"]: r for r in avis}
    for k, r in d.items():
        assert attendus[k] == (r.get("groupe", ""), r.get("avis_resultats", ""))
        if r["classement"] == "retenu":
            assert (r["stade"] == "résultat") == bool(r["resultat"])
    assert "FORVIS" not in d["26-22357"]["resultat"]
    assert d["26-25713"]["avis_resultats"] == "26-66769 26-72066"
    assert d["26-35397"]["avis_resultats"] == "26-62480"
    assert d["26-62791"]["avis_resultats"] == "26-87420"
    assert not d["26-77392"]["avis_resultats"]
    assert d["26-29682"]["stade"] == "correction"


def test_repertoire():
    flux = StringIO()
    produire(flux)
    assert flux.getvalue() == (DOSSIER / "competences.csv").read_text(encoding="utf-8")
    rows = lire("competences.csv")
    assert len(rows) == 12 and all(r["disponibilite"] == "inconnue" for r in rows)


def test_paires():
    rows = lire("paires.csv")
    assert len({r["siret"][:9] for r in rows}) == len(rows) == 20
    for a, b in zip(rows[::2], rows[1::2], strict=True):
        for k in ("paire", "cpv", "procédure", "nature", "durée"):
            assert a[k] == b[k]
        x, y = sorted([float(a["montant"]), float(b["montant"])])
        assert y <= 1.25 * x
        assert abs(int(a["offres"]) - int(b["offres"])) == int(a["écart_offres"])
    # La sélection fonctionne sans information sur les offres.
    entrees = {
        i: dict(
            codeCPV="72260000",
            procedure="A",
            nature="B",
            dureeMois=12,
            dateNotification="2025-01-01",
            montant=10000,
            acheteur={"id": str(100000000 + i) + "00001"},
        )
        for i in range(20)
    }
    assert apparier(entrees) == [(i, i + 1, 0) for i in range(0, 20, 2)]


def test_site():
    assert page() == (SITE / "diagnostic.html").read_text(encoding="utf-8")
    for p in ("diagnostic.html", "couts.html"):
        source = (SITE / p).read_text(encoding="utf-8")
        assert "default-src 'none'" in source
        assert all(
            m not in source
            for m in ("fetch(", "localStorage", "sessionStorage", "XMLHttpRequest")
        )
        assert p in (SITE / "releve.html").read_text(encoding="utf-8")
