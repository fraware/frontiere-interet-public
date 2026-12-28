from scripts.echantillons import lire
from scripts.persistance12 import suivi, arbitrer
from scripts.recidive12 import recurrences
from scripts.actualiser12 import actualiser
from scripts.economie12 import comparer
from datetime import date
from collections import Counter
import json, pytest


def test_correspondance():
    rr = [r for y in range(2023, 2026) for r in lire(f"notices{y}.csv")]
    assert len(rr) == len(set(r["id"] for r in rr)) == 1198
    assert len(set(r["groupe"] for r in rr)) == 851
    assert all(len(r["empreinte_notice"]) == 64 for r in rr)
    assert sum(bool(r["empreinte_pdf"]) for r in rr[:796]) == 672
    assert sum(r["lecture"] == "écarté" for r in rr[:796]) == 70
    assert Counter(len(r["exercices"].split()) for r in recurrences()) == {2: 38, 3: 7}


def test_economie():
    rr = lire("perimetres.csv")
    assert len(rr) == 106
    a = list(comparer(rr))
    assert len(a) == 50
    assert [
        sum(r[k] == "différent" for r in a)
        for k in ("forme", "technique", "prix", "execution")
    ] == [16, 15, 18, 19]
    assert len({(r["acheteur"], r["marche"]) for r in lire("transmissions.csv")}) == 17


def test_calendrier():
    rr = lire("calendrier.csv")
    assert all(
        r["debut_prevu"] < r["borne"] and r["revue_six_mois"] < r["borne"] for r in rr
    )
    assert len(rr) == 358
    assert len({r["groupe"] for r in rr if r["borne"].startswith("2027")}) == 25
    assert next(r["borne"] for r in rr if r["id"] == "26-5794") == "2027-04-13"


def test_suivi():
    base = dict(
        episode="a",
        origine="2024-01-31",
        protocole="p",
        tache="X",
        agent="A",
        temoin="T",
        lot_origine="l",
        piece_origine="o",
        accord="oui",
        autonomie_acceptee="oui",
    )
    obs = dict(
        episode="a",
        mois="3",
        date="2024-04-30",
        protocole="p",
        issue="mesurée",
        agent="B",
        temoin="T",
        lot="2",
        piece="v",
        sortie_acceptee="oui",
        seuils_tenus="oui",
        sans_appui="oui",
    )
    gel = date(2025, 1, 1)
    b = suivi([base], [obs], gel)
    assert (
        b[3]["succès avec relève"] == 1
        and b[6]["manquante"] == 1
        and b[12]["future"] == 1
    )
    assert suivi([], [], gel)[3]["part_parmi_mesurées"] is None
    for o in [
        dict(obs, piece="o"),
        dict(obs, date="2024-05-31"),
        dict(obs, temoin="B"),
        dict(obs, episode="b"),
    ]:
        with pytest.raises(ValueError):
            suivi([base], [o], gel)
    assert suivi([base], [dict(obs, sans_appui="non")], gel)[3]["échec"] == 1


def test_arbitrages_fictifs():
    a = [dict(r, domaine="IA", motif="simulation") for r in lire("sondage.csv")]
    b = [dict(a[0], domaine="Santé")] + a[1:]
    assert arbitrer(a, b, [])["distribution_finale"] is None
    d = dict(
        id=a[0]["id"], motif="simulation", piece="p", arbitre="c", decision="Santé"
    )
    assert arbitrer(a, b, [d])["distribution_finale"]["Santé"] == 1
    with pytest.raises(ValueError):
        arbitrer(a, b, [d, d])


def test_veille(tmp_path, monkeypatch):
    import scripts.actualiser12 as mod

    class Horloge(date):
        @classmethod
        def today(cls):
            return date(2026, 12, 28)

    monkeypatch.setattr(mod, "date", Horloge)
    (tmp_path / "index.json").write_text("{}")
    f = tmp_path / "2026-10-01"
    r = dict(
        idweb="26-1",
        dateparution=f.name,
        objet="Télérelève",
        nomacheteur="X",
        nature="APPEL_OFFRE",
        etat="INITIAL",
        datelimitereponse=None,
    )
    f.write_text(json.dumps([r]))

    def maj():
        actualiser(tmp_path, date(2026, 10, 1), tmp_path)

    maj()
    p = tmp_path / "index.json"
    before = p.read_bytes()
    maj()
    assert before == p.read_bytes()
    f.write_text(json.dumps([r, r]))
    with pytest.raises(ValueError):
        maj()
    assert before == p.read_bytes()


def test_origine_non_independante():
    base = dict(
        episode="a",
        origine="2024-01-31",
        protocole="p",
        tache="X",
        agent="A",
        temoin="A",
        lot_origine="l",
        piece_origine="o",
        accord="oui",
        autonomie_acceptee="oui",
    )
    with pytest.raises(ValueError):
        suivi([base], [], date(2026, 1, 1))
