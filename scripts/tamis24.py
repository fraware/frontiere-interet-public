"""Chercher les clauses de remise dans une seconde représentation des avis."""

from scripts.echantillons import lire
from scripts.collecte12 import collecter
from pathlib import Path
import sys, json, re, hashlib


def passages(p):
    t = lire("formulaires24.csv")
    ids = {x["avis"] for x in t}
    empreintes = {
        x["avis"]: x["sha256"]
        for mois in range(1, 13)
        for x in lire(f"boamp_{mois:02}_23.csv")
    }
    collecter(p, sorted(ids))
    for k in sorted(ids):
        b = (p / (k + ".json")).read_bytes()
        if hashlib.sha256(b).hexdigest() != empreintes[k]:
            raise ValueError(k)
        s = json.loads(b)["donnees"]
        for m in re.finditer(
            r'(?:date limite (?:de|des|pour)|remise des (?:plis|offres)|réception des (?:plis|offres)|devront parvenir|date de clôture|dlro|déposés? (?:avant|au plus tard)|remises? (?:avant|au plus tard))[^"}]{0,105}',
            s,
            re.I,
        ):
            if re.search(
                r"\d{1,2}(?:[-./]\d{1,2}| (?:janv|fév|mars|avr|mai|juin|juil|août|sept|oct|nov|déc))",
                m[0],
                re.I,
            ):
                yield k, m[0]


if __name__ == "__main__":
    for k, texte in passages(Path(sys.argv[1])):
        print(k, texte)
