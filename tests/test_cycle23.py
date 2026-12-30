"""Recalculs hors ligne du cycle 23 à partir des registres publiés."""

from scripts.echantillons import lire
from scripts.irve23 import parc, instant
from scripts.continuite23 import analyser
from scripts.heures23 import lire_heures, DEBUT
from scripts.selection23 import prevoir
from pathlib import Path
from datetime import timedelta, date
import json
from decimal import Decimal
from statistics import median
import pytest


def test_releves():
    ids = parc(Path("demande/etats22.csv"))
    rows = list(
        map(json.loads, Path("demande/releves23.jsonl").read_text().splitlines())
    )
    r = list(analyser(ids, rows, 120))
    assert [{k: str(v) for k, v in x.items()} for x in r] == lire("continuite23.csv")
    assert len(rows) == 8 and len(r) == 43
    for x in r:
        if x["parc"]:
            assert x["parc"] == sum(
                x[k]
                for k in ("absents", "anciens", "inconnus", "service", "hors_service")
            )
    assert [sum(x[k] or 0 for x in r) for k in ["sorties", "retours"]] == [3, 3]


def test_trous(tmp_path):
    ids = ["FR1234"]
    assert len(list(lire_heures(tmp_path, DEBUT + timedelta(days=31)))) == 720

    def point(minute, etat):
        b = f"id_pdc_itinerance,horodatage,etat_pdc\nFR1234,{DEBUT.isoformat()},{etat}\n".encode()
        return instant(ids, b, DEBUT + timedelta(minutes=minute))

    a, b = point(0, "en_service"), point(3, "hors_service")
    assert list(analyser(ids, [a, b], 120))[-1]["sorties"] == ""
    assert list(analyser(ids, [a, b], 180))[-1]["sorties"] == 1
    assert point(1441, "hors_service")["etats"] == "h"
    assert point(-1, "en_service")["etats"] == "X"
    with pytest.raises(ValueError):
        list(analyser(ids, [b, a], 120))


def test_ouvrages():
    t = lire("liens23.csv")
    assert len(set(x["avis"] for x in t) | set(x["attribution"] for x in t)) == 36
    for r in lire("ouvrages23.csv"):
        assert sorted(x["cote"] for x in t if x["origine"] == r["origine"]) == [
            "origine",
            "retour",
        ]


def test_avis():
    t = [r for m in range(1, 13) for r in lire(f"boamp_{m:02}_23.csv")]
    assert len(t) == len(set(r["avis"] for r in t)) == 8597
    assert [sum(int(r[k]) for r in t) for k in ("ancien", "strict", "large")] == [
        1351,
        3907,
        6052,
    ]
    for r in t:
        assert int(r["large"]) == (r["nature"] == "APPEL_OFFRE")
        if r["strict"] == "1" and r["ancien"] == "0":
            assert date.fromisoformat(r["reception"]) > date.fromisoformat(r["date"])


def test_selection():
    a = lire("alertes23.csv")
    t = a + lire("abstentions23.csv")
    assert (
        len({x["ancre"] for x in t}) == 6886
        and sum(bool(x["retour"]) for x in t) == 101
    )
    assert len(a) == 37 and sum(int(x["succes"]) for x in a) == 2
    assert prevoir([date(2023, 1, 1)])[1] is None
    for r in a:
        d = prevoir([date.fromisoformat(r[k]) for k in ("precedente", "derniere")])[1]
        assert str(d) == r["cible"]
        assert int(r["succes"]) == bool(
            r["observe"] and abs((date.fromisoformat(r["observe"]) - d).days) <= 90
        )
    assert {
        x[k]
        for x in lire("sequences23.csv")
        for k in ("avant", "ancre", "retour")
        if x[k]
    } == {x["avis"] for x in lire("pieces23.csv")}


def test_comptes():
    t = lire("clotures23.csv")
    assert len(set(x["seao"] for x in t)) == 736
    assert (
        sum(x["fin"].startswith("2024") and x["variation"] == "stable" for x in t)
        == 274
    )
    for r in t:
        assert Decimal(r["final_cad"]) - Decimal(r["initial_cad"]) == Decimal(
            r["ecart_cad"]
        )
    for r in lire("collectivites23.csv"):
        assert not r["charges_directes_executees_eur"]


def test_emploi():
    t = lire("offres23.csv")
    assert len(t) == 2167
    for r in lire("emploi23.csv"):
        v = [
            int(x["jours"])
            for x in t
            if x["jours"]
            and x["metier"] == r["metier"]
            and x["versant"] == r["versant"]
        ]
        assert len(v) == int(r["dates"])
        if len(v) >= 20:
            assert median(v) == float(r["mediane"])
        else:
            assert not r["mediane"]


def test_archives():
    ids = {x["id"]: x["sha256"] for x in lire("reprise19.csv")}
    for r in lire("reprises23.csv") + lire("agrements23.csv"):
        assert r["archive"] == ids[r["id"]]
    assert lire("agrements23.csv")[0]["code"] == "0"


def test_navigation():
    t = lire("parcours23.csv")
    assert len(t) == 27 and sum(bool(x["cible"]) for x in t) == 7
    assert sum(x["etat"] == "navigation vérifiée" for x in t) == 6


def test_bornes():
    lignes = list(
        map(json.loads, Path("demande/releves23.jsonl").read_text().splitlines())
    )
    etats = "".join(x.get("etats", "") for x in lignes)
    total = next(x for x in lire("bornes23.csv") if x["reseau"] == "ensemble")
    assert len(etats) == int(total["points_fois_coupes"]) == 36253
    assert etats.count("S") == int(total["service"]) == 9710
    assert etats.count("H") == int(total["hors_service"]) == 374
    assert round(etats.count("S") / len(etats), 6) == float(total["borne_basse"])
    assert round(1 - etats.count("H") / len(etats), 6) == float(total["borne_haute"])


def test_memes_series():
    t = [r for r in lire("calendrier23.csv") if r["commun"] == "1"]
    assert len(t) == 20
    assert sorted(int(x["erreur_intervalle"]) for x in t if x["retour"]) == [-34, 31]
    assert sorted(int(x["erreur_annuelle"]) for x in t if x["retour"]) == [349, 375]


def test_fin_diffusion():
    t = lire("diffusion23.csv")
    assert sum(int(x["inconnue"]) for x in t) == 2145
    assert sum(int(x["conflit"]) for x in t) == 10
    assert sum(int(x["connue"]) for x in t) == 3897
    assert all(int(x["accord"]) <= int(x["controle"]) <= int(x["connue"]) for x in t)
    assert sum(
        int(x["connue"]) - int(x["accord"]) + int(x["inconnue"]) + int(x["conflit"])
        for x in t
    ) == len(lire("indices23.csv"))


def test_vauban():
    from scripts.vauban23 import produire

    a, b = list(produire())
    assert a["simulation_centimes"] - b["simulation_centimes"] == 612200
    assert a["reste_centimes"] == 564
    assert all(
        x["plafond_par_etp_centimes"] * 5 == x["simulation_centimes"] for x in (a, b)
    )


def test_jurys():
    t = lire("concours23.csv")
    assert len(t) == 14
    for an, voie, n, lp in [
        (2023, "interne", 81, 29),
        (2023, "externe", 122, 95),
        (2025, "interne", 28, 13),
        (2025, "externe", 43, 43),
        (2026, "interne", 46, 8),
        (2026, "externe", 68, 68),
    ]:
        g = [x for x in t if int(x["session"]) == an and x["voie"] == voie]
        assert sum(int(x["postes"]) for x in g) == n
        assert sum(int(x["liste_principale"]) for x in g) == lp
        assert sum(int(x["deficit_liste"]) for x in g) == n - lp
        assert all(not x["prises_de_poste"] for x in g)


def test_depenses():
    t = {x["seao"]: x for x in lire("clotures23.csv")}
    assert "1773297" not in t
    assert sum(x["archive"] == "decembre-2023.zip" for x in t.values()) == 95
    u = lire("depenses23.csv")
    assert set(t) == {x["seao"] for x in u}
    assert sum(int(x["lignes"]) for x in u) == 48
    for x in u:
        c = t[x["seao"]]
        assert c["reference"] == x["reference"]
        if x["total_cad"]:
            exact = Decimal(c["initial_cad"]) + Decimal(x["total_cad"]) == Decimal(
                c["final_cad"]
            )
            ordre = all(
                c["adjudication"] <= d <= c["fin"] for d in x["dates"].split(" | ")
            )
            assert int(x["rapprochement"]) == (ordre and exact)
    assert sum(int(x["rapprochement"]) for x in u) == 29
    assert (
        sum(int(x["rapprochement"]) for x in u if x["meme_exercice_2024"] == "1") == 7
    )


def test_lecture_connecteurs():
    b = (
        "id_pdc_itinerance,horodatage,etat_pdc,etat_prise_type_2,etat_prise_type_ef\n"
        "a,2026-12-30T17:01:00+00:00,hors_service,hors_service,\n"
        "b,2026-12-30T17:00:00+00:00,en_service,fonctionnel,hors_service\n"
    ).encode()
    x = instant(["a", "b", "c"], b, DEBUT, enrichir=True)
    assert (x["etats"], x["prises"], x["moins_une_heure"]) == ("HS-", "HM-", "10-")
    t = lire("prises23.csv")
    assert len(t) == 6 and len(set(x["point"] for x in t)) == 4
    assert sum(bool(x["apres"]) for x in t) == 5
    for x in t:
        assert x["horloge_avance"] == "1"


def test_panne_ou_flux():
    from scripts.heures23 import indicateurs

    ids = ["FR123a", "FR123b"]
    b = (
        "id_pdc_itinerance,horodatage,etat_pdc,etat_prise_type_2\n"
        "FR123a,2026-12-30T17:01:00+00:00,hors_service,hors_service\n"
        "FR123b,2026-12-30T17:00:00+00:00,hors_service,fonctionnel\n"
    ).encode()
    x = instant(ids, b, DEBUT, enrichir=True)
    (y,) = indicateurs(ids, [x])
    assert y["messages_moins_une_heure"] == 1
    assert y["hors_service_avec_prises_hors_service"] == 1
    assert y["hors_service_avec_prise_fonctionnelle"] == 1
    with pytest.raises(ValueError):
        list(indicateurs(ids, [dict(x, prises="x")]))


def test_phases_echec():
    from scripts.reprises23 import phases

    r = phases(
        dict(id="suite.territoriale", code=7, controle_s=92, construction_et_base_s=0.0)
    )
    assert r["construction_et_controle_cumules_s"] == 92
    assert not r["controle_s"] and not r["construction_et_base_s"]


def test_relance_suite():
    (premier,) = [x for x in lire("reprises23.csv") if x["id"] == "suite.territoriale"]
    (second,) = lire("relance23.csv")
    assert premier["code"] == "7" and second["code"] == "0"
    assert all(
        premier[k] == second[k] for k in ("node", "postgres", "npm", "archive", "id")
    )
    assert abs(
        sum(
            Decimal(second[k])
            for k in (
                "preparation_s",
                "installation_s",
                "construction_et_base_s",
                "controle_s",
            )
        )
        - Decimal(second["total_s"])
    ) <= Decimal("0.03")
