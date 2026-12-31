from scripts.echantillons import lire
from datetime import date
from collections import Counter


def test_paiements():
    t = lire("paiements20.csv")
    assert len(t) == len({(r["annee"], r["mandat"]) for r in t}) == 61
    c = Counter()
    for r in t:
        assert r["mandat"] != "16549"
        assert r["mandatement"] <= r["paiement"] and r["paiement"][:4] == r["annee"]
        assert int(r["ttc_centimes"]) == int(r["ht_centimes"]) + int(r["tva_centimes"])
        c[r["annee"]] += int(r["ttc_centimes"])
    assert c == {"2015": 153003436, "2016": 445621210, "2017": 84384434}
    assert sum(c.values()) == 504140301 + 178868779


def test_repas():
    t = lire("repas20.csv")
    assert len(t) == 11 and sum(int(x["achats_ttc_centimes"]) for x in t) == 295523359
    assert sum(int(x["ecart_centimes"]) != 0 for x in t) == 5
    for x in t:
        n = int(x["repas"])
        a = int(x["achats_ttc_centimes"])
        assert (2 * a + n) // (2 * n) == int(x["denrees_calcule_centimes"])
        if x["total_implicite_centimes"]:
            assert int(x["total_implicite_centimes"]) == a + int(
                x["hors_denrees_implicite_centimes"]
            )


def test_mentions():
    t = lire("recoupement20.csv")
    assert len(t) == 281 and sum(bool(r["proposition"]) for r in t) == 112
    assert sum(bool(r["decp"]) for r in t) == 3
    u = [x for x in lire("controle20.csv") if x["nom_concordant"] == "1"]
    assert len(u) == 112 and len({r["siren"] for r in u}) == 56
    assert sum(bool(r["sites"]) for r in u) == 65


def test_mesures():
    t = lire("chronometre20.csv")
    assert {x["archive"] for x in t} == {x["sha256"] for x in lire("reprise19.csv")}
    for x in t:
        assert (
            x["code"] == "0"
            and abs(
                float(x["total_s"])
                - float(x["installation_s"])
                - float(x["execution_s"])
            )
            < 0.011
        )
    t = lire("traces20.csv")
    assert len(t) == 108 and len({x["id"] for x in t}) == 27
    assert sum(x["etat"] == "révision du dépôt lié" for x in t) == 9


def test_reseau():
    t = lire("points20.csv")
    assert len(t) == len(set(x["point"] for x in t)) == 1122
    assert len(set(x["station"] for x in t)) == 552
    assert len(set(x["insee"] for x in t)) == 221
    assert all(not x["incident"] and not x["retablissement"] for x in t)
    u = lire("echeances20.csv")
    assert len(u) == 8 and sum(int(x["dans_180_jours"]) for x in u) == 2
    for x in u:
        assert (
            date.fromisoformat(x["fin_exclue"]) - date.fromisoformat(x["publication"])
        ).days == int(x["avance_jours"])
