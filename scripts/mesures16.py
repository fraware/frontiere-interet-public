"""Recalculer les seuils, les alertes historiques et les continuités nominales."""

from datetime import date, timedelta
from decimal import Decimal as D
from collections import defaultdict
from scripts.echantillons import lire, ecrire
from scripts.registre15 import corpus
from scripts.suivi_sepia import normaliser


def seuils():
    groupes = defaultdict(list)
    for r in lire("strictes.csv"):
        groupes[r["paire"]].append(r)
    for p in lire("perimetres14.csv"):
        a, b = groupes[p["paire"]]
        x, y = D(a["montant"]), D(b["montant"])
        if min(x, y) <= 0:
            raise ValueError(p)
        yield dict(
            paire=p["paire"],
            fonction=a["fonction"],
            a=x,
            b=y,
            seuil_volume_A_sur_B=f"{x/y:.6f}",
            **{
                "variation_"
                + str(k): (
                    "deux ordres possibles"
                    if abs(x - y) * 100 < k * (x + y)
                    else (
                        "égalité limite"
                        if abs(x - y) * 100 == k * (x + y)
                        else "ordre conservé"
                    )
                )
                for k in (5, 10, 20, 30, 50)
            },
            reserve=p["decision"],
        )


def historique():
    """Un événement par acheteur, secteur et date prévue. Fenêtres closes uniquement."""
    d = {r["id"]: r for r in corpus() if r["stade"] == "consultation"}
    bornes = defaultdict(list)
    for r in lire("calendrier.csv"):
        t = date.fromisoformat(r["borne"])
        if t + timedelta(days=90) > date(2026, 9, 30):
            continue
        a = d[r["id"]]
        if date.fromisoformat(a["date"]) >= t - timedelta(days=180):
            continue
        bornes[normaliser(a["acheteur"]), a["secteur"], t].append(r)
    for (nom, s, t), rr in sorted(bornes.items()):
        if not nom:
            continue
        ids = {r["id"] for r in rr}
        procedures = {d[i]["procedure"] for i in ids}

        def fenetre(lo, hi):
            return " ".join(
                sorted(
                    i
                    for i, v in d.items()
                    if i not in ids
                    and normaliser(v["acheteur"]) == nom
                    and v["secteur"] == s
                    and (not v["procedure"] or v["procedure"] not in procedures)
                    and lo <= (date.fromisoformat(v["date"]) - t).days <= hi
                )
            )

        yield dict(
            acheteur=nom,
            secteur=s,
            borne=t.isoformat(),
            avis=" ".join(sorted(ids)),
            lots=len(rr),
            mention=int(any(r["renouvellement"] == "mention" for r in rr)),
            avant=fenetre(-180, -91),
            proche=fenetre(-90, -1),
            apres=fenetre(0, 89),
        )


def suites():
    d = {r["id"]: r for r in corpus()}
    noms = defaultdict(set)
    for r in lire("attributions15.csv") + lire("formulaires15.csv"):
        if r["avis"] in d and r["titulaires"]:
            noms[d[r["avis"]]["groupe"]].add(r["titulaires"])
    for g in lire("retours.csv"):
        ids = g["consultations"].split()
        for i, j in zip(ids, ids[1:]):
            a, b = (noms[d[k]["groupe"]] for k in (i, j))
            yield dict(
                acheteur=g["acheteur"],
                secteur=g["secteur"],
                avant=i,
                apres=j,
                jours=(
                    date.fromisoformat(d[j]["date"]) - date.fromisoformat(d[i]["date"])
                ).days,
                noms_a=" | ".join(sorted(a)),
                noms_b=" | ".join(sorted(b)),
                communs=" | ".join(sorted(a & b)),
                lecture=(
                    "incomplet"
                    if not a or not b
                    else "recoupement nominal" if a & b else "aucun libellé commun"
                ),
            )


def lots():
    rows = lire("attributions15.csv")
    for i, j in [(1, 1), (2, None), (3, 2), (4, 3)]:

        def resultat(avis, k):
            rr = [r for r in rows if r["avis"] == avis and r["lot"] == f"LOT-{k:04}"]
            if not rr or not all(r["titulaires"] for r in rr):
                raise ValueError(avis)
            return rr[0]["intitule"], {r["titulaires"] for r in rr}

        u, a = resultat("24-62652", i)
        v, b = resultat("26-19514", j) if j else ("", set())
        yield dict(
            avis_a="24-62652",
            lot_a=i,
            objet_a=u,
            avis_b="26-19514",
            lot_b=j or "",
            objet_b=v,
            portee={
                1: "même intitulé fonctionnel",
                2: "aucun équivalent isolé",
                3: "même intitulé fonctionnel",
                4: "partielle, prise AC non précisée",
            }[i],
            avant=" | ".join(sorted(a)),
            apres=" | ".join(sorted(b)),
            maintenus=" | ".join(sorted(a & b)),
            part_conservee=f"{len(a&b)}/{len(a)}" if j else "",
        )


if __name__ == "__main__":
    for nom, f in [
        ("sensibilite", seuils),
        ("historique", historique),
        ("successions", suites),
        ("continuite", lots),
    ]:
        ecrire(nom + "16.csv", list(f()))
