"""Encadrer les états non observés et isoler la contribution propre du calendrier."""

from scripts.echantillons import lire, ecrire
from collections import defaultdict, Counter
from datetime import date, timedelta
from scripts.selection23 import D, FIN


def bornes(t):
    groupes = defaultdict(Counter)
    for x in t:
        if x["reseau"] == "tous":
            continue
        for k in ("parc", "service", "hors_service"):
            for r in (x["reseau"], "ensemble"):
                groupes[r][k] += int(x[k])
    for r, c in sorted(groupes.items()):
        n = c["parc"]
        a = c["service"]
        b = c["hors_service"]
        yield dict(
            reseau=r,
            points_fois_coupes=n,
            service=a,
            hors_service=b,
            indetermines=n - a - b,
            part_classee=round((a + b) / n, 6),
            borne_basse=round(a / n, 6),
            borne_haute=round((n - b) / n, 6),
        )


def calendrier(t):
    for x in t:
        annuel = date.fromisoformat(x["derniere"]) + timedelta(days=365)
        retour = date.fromisoformat(x["observe"]) if x["observe"] else None
        complet = D + timedelta(days=90) <= annuel <= FIN - timedelta(days=90)
        yield dict(
            ancre=x["ancre"],
            retour=x["retour"],
            intervalle=x["cible"],
            annuel=annuel,
            commun=int(complet),
            erreur_intervalle=(
                (retour - date.fromisoformat(x["cible"])).days if retour else ""
            ),
            erreur_annuelle=(retour - annuel).days if retour and complet else "",
        )


if __name__ == "__main__":
    ecrire("bornes23.csv", list(bornes(lire("continuite23.csv"))))
    ecrire("calendrier23.csv", list(calendrier(lire("alertes23.csv"))))
