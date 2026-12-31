"""Contrôle secondaire des collisions et de la proximité des titulaires des paires."""

import sys
from pathlib import Path

from scripts.echantillons import lire, ecrire
from scripts.longitudinal import fichier


def comparer(rows):
    a = lire("fonctions.csv")

    def cle(r):
        return r["siret"][:9], r["marche"]

    attendus = {(r["mois"], int(r["rang"])): r for r in a}
    variantes = {cle(r): set() for r in a}
    for m, i, r in rows:
        if not m.startswith("2025"):
            continue
        k = ((r.get("acheteur") or {}).get("id", "")[:9], r.get("id"))
        if k not in variantes:
            continue
        variantes[k].add((r.get("dateNotification"), r.get("objet")))
        if (m, i) in attendus:
            lu = attendus.pop((m, i))
            if not (
                k == cle(lu)
                and lu["objet"] == " ".join(r["objet"].split())
                and lu["offres"] == str(r["offresRecues"])
                and lu["titulaires"]
                == " ".join(t["titulaire"]["id"] for t in r["titulaires"])
            ):
                raise ValueError((m, i))
    if attendus:
        raise ValueError("Observations manquantes")
    for x, y in zip(a[::2], a[1::2], strict=True):
        commun = sorted(
            {t[:9] for t in x["titulaires"].split() if t.isdigit() and len(t) == 14}
            & {t[:9] for t in y["titulaires"].split() if t.isdigit() and len(t) == 14}
        )
        yield dict(
            paire=x["paire"],
            fonction=x["fonction"],
            variantes_a=len(variantes[cle(x)]),
            variantes_b=len(variantes[cle(y)]),
            meme_cpv="oui" if x["cpv"] == y["cpv"] else "non",
            siren_commun=" ".join(commun),
            ecart=abs(int(x["offres"]) - int(y["offres"])),
        )


if __name__ == "__main__":
    ecrire("controle_paires.csv", list(comparer(fichier(Path(sys.argv[1])))))
