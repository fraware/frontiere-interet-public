"""Relecture interne. Les références retenues après examen restent séparées des cotations."""

from scripts.echantillons import lire, ecrire
from scripts.echantillon13 import tirage
from scripts.suivi_sepia import normaliser
from hashlib import sha256
from pathlib import Path
import sys, json, re

REGLE = re.compile(
    r"\b(ia|intelligence artificielle|apprentissage automatique|algorithme\w*|machine learning|chatbot|modele de langage|telemedecine|imagerie|scanner|radiologi\w*|teleconsultation|teleradiologie|irve|recharge\w*|tele ?relev\w*|radio ?relev\w*|telecomptage|lidar\w*|lasergrammetri\w*|photogrammetr\w*|orthophot\w*|nuage[s]? de points|releve[s]? 3d)\b"
)
DECISIONS = {
    "26-89915": "véhicule, recharge décrite comme caractéristique",
    "26-13531": "titres restaurant",
    "26-57503": "imagerie optique, finalité médicale non établie",
    "25-112089": "consommables de radiologie, équipement non établi",
    "25-141748": "omission confirmée, service de recharge",
}


def examiner(initial, complement, pdf):
    rows = []
    for a in lire("sondage.csv") + [dict(id=k) for k in tirage()]:
        k = a["id"]
        premier = "sha256" in a
        raw = ((initial if premier else complement) / (k + ".json")).read_bytes()
        r = json.loads(raw)
        if k != r["idweb"] or not "2025-10-01" <= r["dateparution"] <= "2026-09-30":
            raise ValueError(k)
        if premier and (
            sha256((pdf / (k + ".pdf")).read_bytes()).hexdigest() != a["sha256"]
            or a["date"] != r["dateparution"]
            or normaliser(a["objet"]) != normaliser(r["objet"])
        ):
            raise ValueError(k)
        m = REGLE.search(normaliser(r["donnees"] + " " + r["objet"]))
        if bool(m) != (k in DECISIONS):
            raise ValueError("Relire " + k)
        rows.append(
            dict(
                id=k,
                date=r["dateparution"],
                lot="initial" if premier else "complément",
                sha256_json=sha256(raw).hexdigest(),
                source=r["url_avis"],
                signal=m.group() if m else "",
                lecture=DECISIONS.get(k, "aucun motif détecté"),
            )
        )
    if len({r["id"] for r in rows}) != 750:
        raise ValueError("Tirage incomplet")
    return rows


if __name__ == "__main__":
    ecrire("lecture13.csv", examiner(*map(Path, sys.argv[1:])))
