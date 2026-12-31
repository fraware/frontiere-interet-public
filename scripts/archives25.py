"""Contrôler les mentions rectificatives dans l'archive XML annuelle, seconde représentation DILA."""

from scripts.formulaires24 import originaux
from scripts.echantillons import lire, ecrire
from scripts.suivi_sepia import normaliser
from scripts.rectificatifs25 import mentions
from pathlib import Path
import xml.etree.ElementTree as ET
import hashlib, sys, json


def verifier(p):
    t = {x["avis"]: x for x in lire("rectificatifs25.csv")}
    vus = set()
    for k, b, url, lot in originaux(p / "xml", t):
        r = ET.fromstring(b)
        x = t[k]
        if (
            x["origine"] not in [v.text for v in r.findall(".//IDWEB")]
            or k in vus
            or r.findtext(".//IDWEB") != k
            or r.findtext("GESTION/INDEXATION/DATE_PUBLICATION") != x["publication"]
        ):
            raise ValueError(k)
        vus.add(k)
        texte = " ".join(r.find("DONNEES").itertext())
        z = (p / "lies" / (k + ".json")).read_bytes()
        if hashlib.sha256(z).hexdigest() != x["sha256"]:
            raise ValueError(k)
        info = json.loads(json.loads(z)["donnees"])["RENSEIGNEMENTS_COMPLEMENTAIRES"][
            "RENS_COMPLEMENT"
        ]
        if normaliser(info) not in normaliser(texte):
            raise ValueError(k)
        if (
            x["revision"]
            and x["revision"] not in mentions(texte)
            and not (k == "22-117608" and "9/27/2022" in texte)
        ):
            raise ValueError(k)
        yield dict(avis=k, lot=lot, sha256=hashlib.sha256(b).hexdigest(), source=url)
    if vus != t.keys():
        raise ValueError("archive incomplète")


if __name__ == "__main__":
    ecrire("archives25.csv", list(verifier(Path(sys.argv[1]))))
