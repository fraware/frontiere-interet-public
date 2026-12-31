"""Délais annoncés et réapparitions d'offres, sans imputation de prise de poste."""

from scripts.emploi23 import (
    MANIFESTE,
    REPERTOIRE,
    PARTITIONS,
    verifier_manifeste,
    version_exacte,
    METIERS,
    VERSANTS,
)
from scripts.echantillons import ecrire
from scripts.offres26 import date_fr
from scripts.suivi_sepia import normaliser
from collections import Counter, defaultdict
from statistics import median
import hashlib, json
from datetime import date


def charger():
    m = verifier_manifeste(MANIFESTE.read_bytes())
    nb = Counter()
    candidats = []
    for nom in PARTITIONS:
        h = hashlib.sha256()
        with (REPERTOIRE / "offres_postes" / nom).open("rb") as f:
            for b in f:
                h.update(b)
                x = json.loads(b)
                nb[x["reference"]] += 1
                if (
                    x["versant"] in VERSANTS
                    and x["metier"] in METIERS
                    and x["statut_poste"] == "Vacant"
                ):
                    version_exacte(x)
                    candidats.append(x)
        if h.hexdigest() != m["empreintes_partitions"][nom]:
            raise ValueError(nom)
    return [x for x in candidats if nb[x["reference"]] == 1]


def produire(t):
    groupes = defaultdict(list)
    for x in t:
        a, z, v = [
            date_fr(x[k])
            for k in ("publication_debut", "publication_fin", "date_vacance")
        ]
        k = tuple(
            normaliser(x[l] or "")
            for l in ("versant", "metier", "organisme", "intitule", "localisation")
        )
        if a and z and a <= z and all(k):
            groupes[k].append((a, z, v, x))
    for lignes in groupes.values():
        for a, z, v, x in lignes:
            # La coupure commune précède la date d'extraction des offres.
            if not date(2026, 1, 1) <= z <= date(2026, 6, 30):
                continue
            suite = sorted(
                (u, y["reference"])
                for u, _, w, y in lignes
                if 0 < (u - z).days <= 90 and w == v and v
            )
            yield dict(
                reference=x["reference"],
                cle=x["cle_enregistrement"],
                versant=x["versant"],
                metier=x["metier"],
                debut=a,
                fin=z,
                vacance=v or "",
                decalage_j=(z - v).days if v else "",
                suite=suite[0][1] if suite else "",
                intervalle_j=(suite[0][0] - z).days if suite else "",
            )


def bilan(t):
    for k in sorted({x["metier"] for x in t}):
        g = [x for x in t if x["metier"] == k]
        v = [x["decalage_j"] for x in g if x["decalage_j"] != ""]
        yield dict(
            metier=k,
            n=len(g),
            dates=len(v),
            mediane_j=median(v) if v else "",
            au_moins_90j=sum(y >= 90 for y in v),
            reapparitions=sum(bool(x["suite"]) for x in g),
        )


if __name__ == "__main__":
    t = list(produire(charger()))
    ecrire("postes27.csv", t)
    ecrire("metiers27.csv", list(bilan(t)))
