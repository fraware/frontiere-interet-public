"""Contrôles des lectures, des retraits et des formulaires extérieurs."""
import csv
import io
import re
from itertools import combinations

import pytest

from scripts import contre_enquete as c


def test_retraits():
    d = c.filiation.construire()
    v = c.construire()
    assert c.vue(v) == c.VUE.read_text(encoding="utf-8")
    assert len(v["paires"]) == 12 and len(v["origines"]) == 18
    assert v["groupes"] == dict(meme=["AVI", "CAL", "FAC", "MUS"],
                                partiel=["MAS", "MPE", "PNJ", "SRH"],
                                autre=["CAS", "LOU", "ONP", "PAS", "PAY", "TEL"])
    for n in range(5):
        for retrait in combinations(c.RETRAIT, n):
            supprimes = {i for p in retrait for i in d["retrait"][p]["observations"]}
            restants = {p["tache"] for p in d["paires"]
                        if supprimes.isdisjoint([p["avant"], p["apres"]])}
            assert len(restants) == 34 - sum(
                dict(P01=3, P44=3, P51=6, P58=2)[p] for p in retrait)
            assert restants == set(d["niveaux"]["faits"]) - set(c.pertes(d, set(retrait)))
    appuis = [{v["lignes"][t + suffixe]["piece"] for suffixe in ("-A", "-B")}
              for t in v["groupes"]["meme"]]
    assert set.union(*appuis) == {"P02", "R18", "R19", "R20", "R07", "R08"}
    for p in set.union(*appuis):
        assert sum(p not in groupe for groupe in appuis) == 3


@pytest.mark.parametrize("champ,valeur", [("piece", "P51"), ("piece", "R99"),
                         ("date", "2010"), ("initial", "FAC02"), ("portee", "autre")])
def test_appui(monkeypatch, champ, valeur):
    lire = c.lire

    def modifie(nom, champs):
        lignes = lire(nom, champs)
        if nom == "chronologies":
            lignes["AVI-A"][champ] = valeur
        return lignes

    monkeypatch.setattr(c, "lire", modifie)
    with pytest.raises(ValueError):
        c.construire()


def retour(lecteur):
    s = c.formulaire(lecteur)
    fichier = c.RACINE / "evaluation/contre_enquete" / f"lot_{lecteur}.csv"
    assert s == fichier.read_text(encoding="utf-8")
    lignes = list(csv.reader(io.StringIO(s), delimiter=";"))
    assert len(lignes) == 95
    for ligne in lignes[1:]:
        assert not any(ligne[4:])
        ligne[4:] = ["inaccessible", "", "", "", "", "", "essai"]
    return lignes


def ecrire(path, lignes):
    with path.open("w", encoding="utf-8", newline="") as out:
        csv.writer(out, delimiter=";").writerows(lignes)
    return path


def test_lectures(tmp_path):
    a, b = retour("A"), retour("B")
    assert {x[3] for x in a[1:]} == {x[3] for x in b[1:]}
    assert not set(c.lot("A")).intersection(c.lot("B"))
    ligne = next(x for x in b if x[3] == a[1][3])
    ligne[4:] = a[1][4:] = ["lu", "2019", "fait", "test", "p. 1", "inconnu", ""]
    aa, bb = ecrire(tmp_path / "a", a), ecrire(tmp_path / "b", b)
    r = c.rapprocher(aa, bb)
    assert len(r) == 94 and all(x["identique"] for x in r.values())
    assert sum(x["deux_lectures"] for x in r.values()) == 1
    ligne[5] = "2019-01"
    assert sum(not x["identique"] for x in c.rapprocher(aa, ecrire(bb, b)).values()) == 1
    with pytest.raises(ValueError):
        c.rapprocher(bb, aa)


def test_refus(tmp_path):
    a = retour("A")
    for lignes in (a[:-1], a + [a[1]], a + [a[1][:4] + ["lu", "2019", "fait", "x", "y", "z", ""]]):
        with pytest.raises(ValueError):
            c.charger(ecrire(tmp_path / "a", lignes), "A")
    for i, valeur in [(0, "0"), (3, "https://example.org"), (4, "lu"), (10, "")]:
        lignes = [r[:] for r in a]
        lignes[1][i] = valeur
        with pytest.raises(ValueError):
            c.charger(ecrire(tmp_path / "a", lignes), "A")


def test_dossiers():
    texte = (c.VUE.parent / "PROBLEMES.md").read_text(encoding="utf-8")
    assert re.findall(r"^## (\d+) ·", texte, re.M) == ["01", "02", "03", "04", "05"]
    assert texte.count("**Précédent ") == 5
    for fichier in [c.VUE, c.VUE.parent / "PROBLEMES.md", c.VUE.parent / "BILAN_P014.md",
                    c.RACINE / "evaluation/contre_enquete/README.md"]:
        for lien in re.findall(r"\]\(([^)]+)\)", fichier.read_text(encoding="utf-8")):
            if not lien.startswith(("https://", "#")):
                assert (fichier.parent / lien).is_file()
