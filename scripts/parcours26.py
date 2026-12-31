"""Observations ponctuelles et bornes sur le retour au succès observé."""

from scripts.echantillons import lire, ecrire, DOSSIER
from datetime import datetime
import json


def observations():
    yield from lire("parcours24.csv")
    for d in ("parcours25", "parcours26"):
        for p in sorted((DOSSIER / d).glob("*.json")):
            yield from json.loads(p.read_bytes())


def suivre(t):
    dernier = {}
    echecs = {}
    for x in sorted(t, key=lambda x: x["instant"]):
        k = x["service"]
        fin = datetime.fromisoformat(x["instant"])
        ok = x["etat"] == "contrôlé"
        if ok and not x["sha_cible"]:
            raise ValueError("empreinte manquante")
        avant = dernier.get(k)
        dt = ""
        if avant:
            dt = (fin - avant[0]).total_seconds()
            if dt <= 0:
                raise ValueError("doublon")
        retour = ""
        if not ok:
            echecs.setdefault(k, fin)
        elif k in echecs:
            retour = (fin - echecs.pop(k)).total_seconds()
        yield dict(
            service=k,
            instant=x["instant"],
            etat=x["etat"],
            cible=x["cible"],
            sha=x["sha_cible"],
            intervalle_s=dt,
            modifie=(
                int(avant[1] != x["sha_cible"]) if ok and avant and avant[1] else ""
            ),
            premier_echec_au_succes_s=retour,
        )
        dernier[k] = fin, x["sha_cible"] if ok else ""


if __name__ == "__main__":
    ecrire("parcours26.csv", list(suivre(observations())))
