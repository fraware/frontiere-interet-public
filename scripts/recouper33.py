"""Conserver les deux déclarations candidates du lot de Romans, sans les sommer."""

import sys, hashlib
from pathlib import Path
from scripts.echantillons import lire, ecrire


def relire(p):
    import ijson

    (edition,) = [x for x in lire("editions29.csv") if x["nom"] == "decp-2019.json"]
    with p.open("rb") as f:
        if hashlib.file_digest(f, "sha1").hexdigest() != edition["sha1"]:
            raise ValueError(p)
        f.seek(0)
        for n, a in enumerate(ijson.items(f, "marches.item"), 1):
            if (
                str(a.get("acheteur.id")) == "21260281700018"
                and a.get("dateNotification") == "2021-05-06"
                and any(str(x.get("id")) == "84822369900028" for x in a["titulaires"])
            ):
                yield dict(
                    dossier="2203922",
                    rang=n,
                    identifiant=a["id"],
                    acheteur=a["acheteur.id"],
                    siret="84822369900028",
                    notification=a["dateNotification"],
                    objet=" ".join(a["objet"].split()),
                    montant=a["montant"],
                    source=a.get("source", ""),
                )
        if int(edition["total"]) != n:
            raise ValueError(n)


if __name__ == "__main__":
    ecrire("romans33.csv", list(relire(Path(sys.argv[1]))))
