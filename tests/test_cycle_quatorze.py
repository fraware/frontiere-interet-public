import pytest
from scripts.preuves14 import controle
from scripts.terrain14 import depouiller, traiter
from scripts.echantillons import lire


def test_pieces():
    assert controle() == 25


def test_masques():
    cle = []

    def lot(l):
        rows = []
        for i, r in enumerate(lire("sondage.csv")):
            code = l + str(i)
            cle.append(dict(lot=l, code=code, id=r["id"]))
            rows.append(
                dict(
                    code=code,
                    objet=r["objet"],
                    domaine="indéterminé",
                    motif="exercice fictif",
                    incertitude="",
                )
            )
        return rows

    a, b = lot("A"), lot("B")
    assert depouiller(cle, a, b[::-1])[0][0]["id"] == lire("sondage.csv")[0]["id"]
    for x in (a[:-1], b, a + a[:1], [dict(r, objet="modifié") for r in a]):
        with pytest.raises(ValueError):
            depouiller(cle, x, b)


def test_releve():
    r = dict(
        episode="S",
        autorisation="oui",
        piece_accord="A",
        protocole="P",
        equipe_source="S",
        equipe_reprise="R",
        temoin="T",
        lot_reference="L1",
        lot_reprise="L2",
        preuve_reference="P1",
        preuve_reprise="P2",
        gel="2025-01-01",
        reference="2025-01-02",
        essai="2025-01-03",
        cloture="2025-01-04",
        reference_valide="oui",
        equivalence="oui",
        livraison_acceptee="oui",
        sans_appui="oui",
        unites="20",
        erreurs="0",
        maximum_erreurs="0",
        secondes="20",
        delai_s="30",
        cout_routine_comparable="8",
        piece_routine="Q",
    )
    c = dict(
        episode="S",
        etat="autonome",
        piece="J",
        heures_agent="1",
        taux_agent="10",
        heures_tuteur="1",
        taux_tuteur="20",
        formation_hors_salaires="0",
        secours="0",
        reprises="0",
    )
    assert traiter([r], [c])[0]["ecart_a_la_routine"] == "22.00"
    for k, v in [
        ("temoin", "R"),
        ("autorisation", "non"),
        ("erreurs", "1"),
        ("secondes", "31"),
        ("sans_appui", "non"),
        ("equivalence", "non"),
        ("preuve_reprise", "P1"),
        ("gel", "2025-01-05"),
        ("cout_routine_comparable", "NaN"),
    ]:
        with pytest.raises(ValueError):
            traiter([dict(r, **{k: v})], [c])
    with pytest.raises(ValueError):
        traiter([r, r], [c, c])
    assert not traiter([dict(r, sans_appui="non")], [dict(c, etat="arrêt")])[0][
        "criteres_satisfaits"
    ]
