"""Contrôles de l’édition de décembre et essais entièrement fictifs."""
import csv
from datetime import timedelta
import json
from zipfile import ZipFile

import pytest

from scripts import decisions as d, diagnostic as outil, lecture_exterieure as ext
from scripts.contre_enquete import formulaire, lot


def test_index():
    assert d.vue() == d.VUE.read_text(encoding="utf-8")
    assert len({x["precedent"][:3] for x in d.dossiers()}) == 20
    assert len({x["observations"][:3] for x in d.dossiers()}) == 20


def test_acces():
    with (d.DONNEES / "acces.csv").open(encoding="utf-8") as src:
        lignes = list(csv.DictReader(src, delimiter=";"))
    urls = {k: row[3] for k, row in lot("A").values()}
    assert len(lignes) == 97
    assert {r["piece"]: r["url"] for r in lignes if not r["piece"].startswith("S")} == urls
    assert sum(r["http"] == "200" and r["piece"] in urls for r in lignes) == 84
    for r in lignes:
        if r["http"] == "200":
            assert int(r["octets"]) > 0 and len(bytes.fromhex(r["sha256"])) == 32
        else:
            assert r["octets"] == r["sha256"] == "-"


def test_couts():
    with (d.DONNEES / "couts.csv").open(encoding="utf-8") as src:
        lignes = list(csv.DictReader(src, delimiter=";"))
    totaux = []
    for x in lignes:
        cout = int(x["heures"])*int(x["taux"]) + int(x["achats"]) + int(x["transition"])
        assert cout == int(x["total"])
        totaux.append(cout)
    assert totaux == [21600, 19200, 24600, 14400, 12300, 16200, 1200, 8000, 72000]
    assert (totaux[0]-8400)/60 == 220
    assert (totaux[3]-totaux[4])/60 == 35
    assert (12000-2700)/120 == 77.5
    assert [totaux[-1] // marge + 1 for marge in (30000, 24000)] == [3, 4]


def fictif():
    return json.loads((d.DONNEES / "exemple_fictif.json").read_text(encoding="utf-8"))


def test_exemple():
    x = fictif()
    assert "Suspendre" in outil.rapport(x)
    x["essais"][1]["temoin"] = False
    assert "comparaison_invalide" in outil.rapport(x)
    assert "indetermine" in outil.rapport(x)
    x["essais"][0]["date"] = "2026-01-01"
    with pytest.raises(ValueError):
        outil.rapport(x)
    with pytest.raises(ValueError):
        outil.unique([("qualite", True), ("qualite", False)])


@pytest.mark.parametrize("tache", sorted(outil.corpus()["taches"]))
def test_diagnostic(tache):
    x = outil.preparer(tache, "2027-01-01", "TEST")
    assert "indetermine" in outil.rapport(x)
    j = outil.jour(x["debut"])
    for i, (e, (_, n)) in enumerate(outil.ETAPES.items()):
        x["arret"] = str(j + timedelta(days=n))
        x["essais"].append(dict(fictif()["essais"][0], etape=e, date=x["arret"],
                                lot=f"L{i}", pilote=f"A{i}", piece=f"P{i}"))
    assert "Soumettre" in outil.rapport(x)
    x["essais"][2]["pilote"] = "A0"
    assert "pilote_non_remplace" in outil.rapport(x)
    assert "Soumettre" not in outil.rapport(x)


def test_lots(tmp_path):
    base = tmp_path / "session"
    manifeste = ext.preparer(base)
    fichiers = []
    for lettre in "AB":
        p = base / (lettre + ".zip")
        assert manifeste[p.name] == ext.empreinte(p.read_bytes())
        with ZipFile(p) as z:
            assert set(z.namelist()) == {"consigne.txt", "releve.csv"}
            assert z.read("releve.csv").decode() == formulaire(lettre)
            assert "Rapprochement" not in z.read("consigne.txt").decode()
        cible = base / (lettre + ".csv")
        lignes = formulaire(lettre).splitlines()
        cible.write_text("\n".join([lignes[0]] + [
            s.rsplit(";;;;;;;", 1)[0] + ";inaccessible;;;;;;fictif" for s in lignes[1:]
        ]), encoding="utf-8")
        fichiers.append(cible)
    gels = [ext.empreinte(f.read_bytes()) for f in fichiers]
    b = ext.bilan(*fichiers, *gels)
    assert b["aucune"] == 94 and b["ensemble"] == b["une_seule"] == 0
    with pytest.raises(ValueError):
        ext.bilan(*fichiers, *reversed(gels))
    with pytest.raises(FileExistsError):
        ext.preparer(base)
    with pytest.raises(ValueError):
        ext.preparer(d.RACINE / "prive")
