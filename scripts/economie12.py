"""Croiser les 106 renvois avec les champs économiques déclarés."""

from scripts.paires11 import flux, normaliser
from scripts.echantillons import lire, ecrire
from pathlib import Path
from decimal import Decimal
import re, sys, json
from collections import defaultdict, Counter


def extraire(base):
    idx = {src: r for r in lire("appariements.csv") for src in r["sources"].split()}
    donnees = []
    for m, i, r in flux(base):
        src = f"{m}/{i}"
        if src not in idx:
            continue
        a = idx.pop(src)
        if (r["acheteur"]["id"], r["id"], normaliser(r["objet"]), r["montant"]) != (
            a["siret"],
            a["marche"],
            a["objet"],
            Decimal(a["montant"]),
        ):
            raise ValueError(src)

        def valeurs(k, v):
            return " | ".join(sorted((r.get(k) or {}).get(v) or []))

        objet = r["objet"]
        donnees.append(
            dict(
                paire=a["paire"],
                fonction=a["fonction"],
                siret=a["siret"],
                marche=a["marche"],
                source=src,
                forme=r.get("formePrix", ""),
                technique=valeurs("techniques", "technique"),
                prix=valeurs("typesPrix", "typePrix"),
                execution=valeurs("modalitesExecution", "modaliteExecution"),
                accord=r.get("idAccordCadre", ""),
                modifications=len(r.get("modifications") or []),
                volume=" | ".join(
                    re.findall(
                        r"\b\d+(?:[.,]\d+)?\s+(?:mois|sites?|lots?|repas|copieurs?|postes?|machines?|logements?|ascenseurs?|véhicules?|photocopieurs?|bâtiments?|agents?|équipements?|m2|m²)\b",
                        objet,
                        re.I,
                    )
                ),
                options=" | ".join(
                    re.findall(
                        r"\b(?:option\w*|tranche\w*|recondu\w*|variante\w*|pse)\b",
                        objet,
                        re.I,
                    )
                ),
                libelle=" ".join(objet.split()),
            )
        )
    if idx:
        raise ValueError(idx)
    return donnees


def comparer(rows):
    g = defaultdict(lambda: defaultdict(list))
    for r in rows:
        g[int(r["paire"])][r["siret"]].append(r)
    for i, p in sorted(g.items()):
        a, b = p.values()

        def ecart(k):
            x, y = ({r[k] for r in t} for t in (a, b))
            return (
                "incomplet"
                if "" in x | y
                else (
                    "variable"
                    if max(len(x), len(y)) > 1
                    else "différent" if x != y else "identique"
                )
            )

        yield dict(
            paire=i,
            fonction=a[0]["fonction"],
            **{k: ecart(k) for k in ("forme", "technique", "prix", "execution")},
            indice_volume=any(r["volume"] for r in a + b),
            indice_option=any(r["options"] for r in a + b),
            cout_unitaire="non établi",
        )


if __name__ == "__main__":
    rr = extraire(Path(sys.argv[1]))
    ecrire("perimetres.csv", rr)
    ecrire("ecarts.csv", list(comparer(rr)))
