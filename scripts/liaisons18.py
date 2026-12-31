"""Conserver les preuves des deux côtés avant de qualifier un retour."""

from scripts.registre15 import corpus, lire, ecrire
from collections import defaultdict


def liaisons():
    avis = {r["id"]: r for r in corpus()}
    resultats = defaultdict(list)
    for r in lire("attributions15.csv"):
        if r["procedure"]:
            resultats[r["procedure"]].append(r)
    for r in lire("retours17.csv"):
        if not r["precedent"]:
            continue
        a, b = [avis[r[k]] for k in ("precedent", "id")]
        x, y = [resultats[n["procedure"]] for n in (a, b)]
        diagnostic = "preuve bilatérale insuffisante"
        if x and y:
            if {t["statut"] for t in x} == {"clos-nw"} and any(
                t["titulaires"] for t in y
            ):
                diagnostic = "relance probable après clôture sans attribution"
            elif {t["avis"] for t in x + y} == {"24-62652", "26-19514"}:
                diagnostic = "maintien et réduction du nombre de titulaires sur deux lots comparables"
            else:
                diagnostic = "périmètres des lots à réconcilier"
        row = dict(acheteur=r["acheteur"], fonction=r["fonction"], lecture=diagnostic)
        for s, n, t in [("a", a, x), ("b", b, y)]:
            row["consultation_" + s] = n["id"]
            row["procedure_" + s] = n["procedure"]
            for key in ("avis", "statut", "titulaires"):
                row[key + "_" + s] = " | ".join(sorted({z[key] for z in t if z[key]}))
        yield row


if __name__ == "__main__":
    ecrire("liaisons18.csv", list(liaisons()))
