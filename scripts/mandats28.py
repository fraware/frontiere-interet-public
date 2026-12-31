"""Recomposer les références de décaissement sans les appeler des factures."""

from collections import defaultdict
from decimal import Decimal
from scripts.echantillons import lire, ecrire


def groupes(lignes):
    t = defaultdict(list)
    for a in lignes:
        typ, dep, numero, v, c, i = a["ligne"].split("|")
        if not all([typ, dep, numero, v, c, i]) or a["statut"] != "Paid":
            raise ValueError(a["ligne"])
        t[(a["contrat"], a["fournisseur"], "|".join([typ, dep, numero]))].append(a)
    for (k, v, r), g in sorted(t.items()):
        if len({x["ligne"] for x in g}) != len(g):
            raise ValueError("doublon")
        yield dict(
            contrat=k,
            fournisseur=v,
            reference=r,
            dates=" ".join(sorted({x["date"] for x in g})),
            lignes=len(g),
            montant_usd=sum(Decimal(a["montant_usd"]) for a in g),
            facture="",
            reception="",
            solde="",
        )


if __name__ == "__main__":
    ecrire("mandats28.csv", list(groupes(lire("austin27.csv"))))
