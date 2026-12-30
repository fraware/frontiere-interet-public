"""Offres comportant un intitulé SIC explicite. Aucun rattachement de corps déduit."""

from scripts.emploi23 import (
    MANIFESTE,
    PARTITIONS,
    REPERTOIRE,
    verifier_manifeste,
    version_exacte,
    ecrire,
)
import re, hashlib, json
from datetime import datetime
from collections import defaultdict
from scripts.suivi_sepia import normaliser


def selection():
    m = verifier_manifeste(MANIFESTE.read_bytes())
    for nom in PARTITIONS:
        h = hashlib.sha256()
        with (REPERTOIRE / "offres_postes" / nom).open("rb") as f:
            for b in f:
                h.update(b)
                d = json.loads(b)
                if d["versant"] == "Fonction Publique de l'Etat" and re.search(
                    r"\b(tsic|isic|technicien.{0,30}sic\b|ingénieur.{0,30}sic\b|technicien.{0,20}systèmes d.information)",
                    d["intitule"] or "",
                    re.I,
                ):
                    version_exacte(d)
                    yield d
        if h.hexdigest() != m["empreintes_partitions"][nom]:
            raise ValueError(nom)


def date_fr(t):
    try:
        return datetime.strptime(t or "", "%d/%m/%Y").date()
    except ValueError:
        return None


def produire(t):
    index = defaultdict(list)
    for d in t:
        k = tuple(
            normaliser(d[x] or "") for x in ("organisme", "localisation", "intitule")
        )
        if all(k):
            index[k].append(d)
    if len(set(d["reference"] for d in t)) != len(t):
        raise ValueError("référence répétée")
    for d in t:
        a, z, v = [
            date_fr(d[x])
            for x in ("publication_debut", "publication_fin", "date_vacance")
        ]
        k = tuple(
            normaliser(d[x] or "") for x in ("organisme", "localisation", "intitule")
        )
        suites = sorted(
            (date_fr(x["publication_debut"]), x["reference"])
            for x in index[k]
            if z
            and a
            and z >= a
            and date_fr(x["publication_debut"])
            and date_fr(x["publication_debut"]) > z
        )
        yield dict(
            reference=d["reference"],
            organisme=d["organisme"],
            localisation=d["localisation"],
            intitule=d["intitule"],
            statut=d["statut_poste"],
            debut=a or "",
            fin=z or "",
            vacance=v or "",
            delai_publication_j=(z - a).days if z and a and z >= a else "",
            fin_moins_vacance_j=(
                (z - v).days
                if a and z and z >= a and v and d["statut_poste"] == "Vacant"
                else ""
            ),
            autre_reference=suites[0][1] if suites else "",
            cle=d["cle_enregistrement"],
        )


if __name__ == "__main__":
    ecrire("offres26.csv", list(produire(list(selection()))))
