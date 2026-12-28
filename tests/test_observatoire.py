"""Contrôles croisés des unités de compte et de la session locale."""
import http.client
import json
import threading
from collections import Counter
from decimal import Decimal
from urllib.parse import urlsplit

import pytest

from scripts import demande_technologique as dt
from scripts.diagnostic import rapport
from scripts.interface_releve import serveur
from scripts.rapprocher_contrats import MOIS, selection


def test_revue():
    total, avis, offres = dt.construire()
    assert total == 17084 and len(avis) == 49
    assert Counter(r["stade"] for r in avis.values()) == {
        "consultation": 28, "manifestation": 1, "résultat": 13,
        "correction": 3, "écarté": 3, "incertain": 1}
    groupes = {r["procedure"]: r["secteur"] for r in avis.values()
               if r["stade"] not in {"écarté", "incertain"}}
    assert Counter(groupes.values()) == {"IA": 10, "Santé": 3, "Télérelève": 6,
                                        "Recharge": 16, "Géomatique": 6}
    assert avis["26-90724"]["procedure"] == "26-81432"
    assert avis["26-84008"]["procedure"] == "26-83282"
    assert len(offres) == 18
    for cle, total_attendu in [("26-78877", "1062225.71"), ("26-86430", "78772.50")]:
        assert sum(Decimal(r["euros"]) for (k, _), r in offres.items() if k == cle) == Decimal(total_attendu)
    assert offres["26-80227", "0001"]["euros"] == "?"
    assert dt.vue((total, avis, offres)) == (dt.DOSSIER / "OBSERVATOIRE.md").read_text(encoding="utf-8")


def test_declarations():
    d = json.loads((dt.DOSSIER / "decp.json").read_text(encoding="utf-8"))
    assert sorted(d) == MOIS
    assert sum(r["extrait"]["lignes"] for r in d.values()) == 1269977
    candidats = [x for r in d.values() for x in r["extrait"]["candidats"]]
    assert len(candidats) == 47 and all(selection(x) for x in candidats)
    edp, = [x for x in candidats if x["acheteur"]["id"].startswith("510611056")]
    assert (edp["idAccordCadre"], edp["id"], edp["montant"], edp["dureeMois"]) == (
        "2023A0225", "202423A02", 4000000, 48)
    assert {x["montant"] for x in candidats if x["id"].startswith("2026F07025")} == {540000}
    assert len({x["id"] for x in candidats if x["id"].startswith("2026F07025")}) == 2


def test_ratios():
    assert 4000000 * 12 / 48 == 1000000
    assert round(8820391 / 88.95, 2) == 99161.23
    assert round(8856021 / 88.95, 2) == 99561.79
    assert round(8820391 / 88.95 / 4, 2) == 24790.31
    assert round(110000/12, 2) == 9166.67
    assert 421681 + 846583 + 806077 == 2074341
    assert round(23/12, 2) == 1.92
    assert 404/100 == 4.04


@pytest.fixture
def local():
    http, url = serveur()
    thread = threading.Thread(target=http.serve_forever, daemon=True)
    thread.start()
    try:
        yield urlsplit(url)
    finally:
        http.shutdown()
        thread.join()
        http.server_close()


def test_formulaire(local):
    assert local.hostname == "127.0.0.1"
    c = http.client.HTTPConnection(local.hostname, local.port, timeout=5)
    c.request("GET", local.path)
    r = c.getresponse()
    assert r.status == 200 and r.getheader("Cache-Control") == "no-store"
    assert b"__MODELE__" not in r.read()
    entete = {"Content-Type": "application/json", "Origin": "http://" + local.netloc}
    exemple = (dt.RACINE / "capacites/decision/exemple_fictif.json").read_bytes()
    for data, headers, code in [(exemple, entete, 200), (b"{}", entete, 422),
                                (exemple, {}, 403), (b"x"*65537, entete, 413),
                                (exemple, dict(entete, Origin="http://example.org"), 403)]:
        c.request("POST", local.path, body=data, headers=headers)
        r = c.getresponse()
        assert r.status == code
        texte = r.read().decode()
        if code == 200:
            assert texte == rapport(json.loads(exemple))
    c.request("GET", "/")
    assert c.getresponse().status == 404
    c.close()
