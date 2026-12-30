"""Comparer les passages à la référence, y compris les ressources qui changent."""

from pathlib import Path
from scripts.echantillons import lire, ecrire
import json


def historique():
    ref = {x["service"]: x for x in lire("parcours24.csv")}
    dernier = {}
    for serie in [list(ref.values())] + [
        json.loads(p.read_text())
        for p in sorted(Path("demande/parcours25").glob("*.json"))
    ]:
        if len(serie) != len(ref) or set(x["service"] for x in serie) != ref.keys():
            raise ValueError("périmètre")
        for x in serie:
            k = x["service"]
            if x["instant"] <= dernier.get(k, "") or x["cible"] != ref[k]["cible"]:
                raise ValueError(k)
            dernier[k] = x["instant"]
            yield dict(
                service=k,
                instant=x["instant"],
                etat=x["etat"],
                cible=x["cible"],
                identique=(
                    int(x["sha_cible"] == ref[k]["sha_cible"]) if x["sha_cible"] else ""
                ),
                resultat=x["resultat"],
            )


if __name__ == "__main__":
    ecrire("parcours25.csv", list(historique()))
