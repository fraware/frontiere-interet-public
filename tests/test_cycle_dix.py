"""Contrôles des sélections, de l’export et de la veille hors ligne."""

from collections import Counter
import json
import sqlite3
from xml.etree import ElementTree as ET
import pytest
from scripts.echantillons import borne, lire, sondage, rang
from scripts.diffusion import publier, veille


def test_cohorte():
    c = lire("cohorte.csv")
    assert len({r["id"] for r in c}) == len(c) == 50
    assert [r["id"] for r in c] == sorted([r["id"] for r in c], key=rang)
    assert Counter(r["nouveau_jalon"] for r in c) == {
        "inconnu": 32,
        "abandon": 11,
        "acceleration": 7,
    }
    assert all(
        r["jour365"] <= "2026-12-28"
        and r["construction"][:4] in ("2022", "2023", "2024")
        for r in c
    )


def test_repertoire():
    a = lire("lancements.csv")
    assert len({r["id"] for r in a}) == len(a) == 153
    assert sum(r["serie"] == "initiale" for r in a) == 100
    assert all(
        r["lancement"] <= "2026-12-28" and r["disponibilite"] == "inconnue" for r in a
    )
    projets = {r["id"] for r in a if r["niveau"].endswith("réalisation")}
    assert len(projets) == 118
    assert projets - {r["id"] for r in lire("metiers.csv")} == {
        "espace-membre",
        "messages",
        "projets",
    }


def test_omissions():
    s = lire("sondage.csv")
    assert [r["id"] for r in s] == [r["id"] for r in sondage()]
    assert borne(123406, 150, 0) == 2438 and borne(123406, 150, 2) == 5103
    assert borne(10, 10, 3) == 3 and borne(10, 5, 5) == 10


def test_achats():
    a = lire("fonctions.csv")
    assert len(a) == len({r["siret"][:9] for r in a}) == 40
    assert not {r["siret"][:9] for r in a} & {
        r["siret"][:9] for r in lire("paires.csv")
    }
    for x, y, z in zip(a[::2], a[1::2], lire("controle_paires.csv"), strict=True):
        assert x["paire"] == y["paire"] == z["paire"]
        assert all(x[k] == y[k] for k in ("fonction", "nature", "procedure", "duree"))
        assert abs(int(x["offres"]) - int(y["offres"])) == int(z["ecart"])
        assert int(x["ecart_jours"]) <= 180
        u, v = sorted((float(x["montant"]), float(y["montant"])))
        assert v <= 2 * u


def test_contrats():
    t = lire("trajectoires.csv")
    assert len({r["objet"] for r in t if r["marche"] == "202423A02"}) == 2
    assert [r["nombre"] for r in t if r["marche"] == "2026000000612T"] == [
        "0",
        "1",
        "3",
        "5",
    ]
    c = lire("candidats_decp.csv")
    assert (
        len(c) == 137
        and len({(r["avis"], r["marche"], r["acheteur"]) for r in c}) == 43
    )


def test_base(tmp_path):
    p = tmp_path / "base"
    publier(p)
    with sqlite3.connect(p / "frontiere.sqlite") as db:
        for vue, n in [
            ("repertoire", 115),
            ("bilan_paires", 20),
            ("projets_documentes", 118),
        ]:
            assert db.execute("select count(*) from " + vue).fetchone() == (n,)
        assert db.execute(
            "select count(distinct consultation) from consultations_suivies"
        ).fetchone() == (211,)
    with pytest.raises(FileExistsError):
        publier(p)


def test_veille():
    avis = lire("avis_annuels.csv")
    profil = dict(secteurs=["IA"], termes=[], acheteurs=[], stades=[])

    def n(rss):
        return len(ET.fromstring(rss).findall(".//item"))

    rss, ancien = veille([r for r in avis if r["date"] < "2026-08"], profil)
    assert n(rss) == 87
    rss, etat = veille(avis, profil, ancien)
    assert n(rss) == 10 and n(veille(avis, profil, etat)[0]) == 0
    assert n(veille(avis, dict(profil, termes=["SEPIA"]))[0]) >= 1
    with pytest.raises(ValueError):
        veille(avis, dict(profil, termes=["IA"]), etat)
    with pytest.raises(ValueError):
        veille(avis + avis[:1], profil)
    x = next(r for r in avis if r["id"] == "26-77392")
    assert n(veille([dict(x, objet="Avis révisé")], profil, etat)[0]) == 1
    assert "26-77392" in veille([], profil, etat)[1]["sorties_de_selection"]


def test_scenarios_professionnels():
    from scripts.capacites import qualifier

    for tache, verdict in [
        ("FON", "indetermine"),
        ("OCS", "critere_non_satisfait"),
        ("ESP", "autonomie_demontree_sur_le_perimetre"),
    ]:
        essais = []
        for i, (etape, jour) in enumerate(
            zip(
                ["routine", "incident", "releve", "maintien"],
                ["01-04", "01-14", "04-04", "07-03"],
                strict=True,
            ),
            1,
        ):
            essais.append(
                dict(
                    etape=etape,
                    date="2027-" + jour,
                    lot=f"L{i}",
                    piece=f"P{i}",
                    pilote="A" if i <= 2 or (i == 3 and tache == "FON") else "B",
                    execution=True,
                    qualite=True,
                    delai=True,
                    sans_appui=not (i == 2 and tache == "OCS"),
                    controle=True,
                    temoin=True,
                    usage_reel=True,
                )
            )
        assert (
            qualifier(
                dict(
                    tache=tache,
                    protocole="EX10",
                    debut="2027-01-04",
                    arret="2027-07-03",
                    essais=essais,
                )
            )["verdict"]
            == verdict
        )
