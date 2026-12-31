"""Relecture des lignes nationales par rang et recalcul du groupe de départ."""

import sys, hashlib
from pathlib import Path
from decimal import Decimal
from scripts.echantillons import lire, ecrire
from scripts.retours21 import cohortes
from scripts.notifications25 import SHA


def verifier(p):
    import ijson

    t = {x["avis"]: x for x in lire("contrats24.csv")}
    vus = set()
    for x in cohortes(p / "reseaux"):
        k = x["origine"]
        if (str(x["publication"]), x["retour"], str(x["date_retour"])) != (
            t[k]["publication"],
            t[k]["retour"],
            t[k]["observe"],
        ):
            raise ValueError(k)
        vus.add(k)
    if vus != t.keys():
        raise ValueError("panel")
    n = {int(x["rang"]): x for x in lire("notifications25.csv")}
    with (p / "national").open("rb") as f:
        if hashlib.file_digest(f, "sha1").hexdigest() != SHA:
            raise ValueError("version")
        f.seek(0)
        for i, d in enumerate(ijson.items(f, "marches.item"), 1):
            if i not in n:
                continue
            x = n.pop(i)
            for k, j in [
                ("acheteur.id", "acheteur"),
                ("id", "marche"),
                ("dateNotification", "notification"),
                ("objet", "objet"),
                ("datePublicationDonnees", "publication"),
            ]:
                if str(d[k]) != x[j]:
                    raise ValueError((i, k))
            if Decimal(str(d["montant"])) != Decimal(x["montant"]):
                raise ValueError(i)
    if n:
        raise ValueError("lignes absentes")
    print(i, "lignes nationales relues", len(vus), "séries")


def ouvrages():
    t = lire("notifications25.csv")
    for x in lire("actifs24.csv"):
        v = [r for r in t if r["origine"] == x["initial"]]
        yield dict(
            territoire=x["territoire"],
            avis=x["initial"],
            suite=x["suite"],
            rangs=" ".join(r["rang"] for r in v),
            dates=" ".join(sorted(set(r["notification"] for r in v))),
            inventaire=x["indice"],
            reserve=x["reserve"],
            source=x["source"],
            bon="",
            quantite_certifiee="",
        )


if __name__ == "__main__":
    verifier(Path(sys.argv[1]))
    ecrire("ouvrages25.csv", list(ouvrages()))
