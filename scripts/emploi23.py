"""Étudier les fenêtres de candidature annoncées, une référence par concours ou offre."""

from scripts.indexer_recrutements_nationaux_sqlite import (
    PARTITIONS,
    REPERTOIRE,
    MANIFESTE,
    verifier_manifeste,
    version_exacte,
)
from scripts.echantillons import ecrire
from collections import defaultdict, Counter
from statistics import median, quantiles
import json, hashlib
from datetime import datetime

METIERS = {
    "Administratrice / Administrateur d'outils, de systèmes, de réseaux et/ou de télécoms",
    "Chargée / Chargé de mission numérique",
    "Administratrice / Administratrice de bases de données",
    "Développeuse / Développeur",
    "Responsable Sécurité des Systèmes d'Information - RSSI",
    "Experte / Expert en production, traitement et analyse de données",
}
VERSANTS = {
    "Fonction Publique Territoriale",
    "Fonction Publique de l'Etat",
    "Fonction Publique Hospitalière",
}


def produire():
    m = verifier_manifeste(MANIFESTE.read_bytes())
    n = Counter()
    t = {}
    for nom in PARTITIONS:
        h = hashlib.sha256()
        with (REPERTOIRE / "offres_postes" / nom).open("rb") as f:
            for b in f:
                h.update(b)
                d = json.loads(b)
                r = d["reference"]
                n[r] += 1
                if d["metier"] not in METIERS or d["versant"] not in VERSANTS:
                    continue
                version_exacte(d)
                try:
                    a, z = [
                        datetime.strptime(d[k] or "", "%d/%m/%Y").date()
                        for k in ("publication_debut", "publication_fin")
                    ]
                    delta = (z - a).days
                    if delta < 0:
                        delta = None
                except ValueError:
                    delta = None
                t[r] = (d["metier"], d["versant"], delta, d["cle_enregistrement"])
        assert h.hexdigest() == m["empreintes_partitions"][nom]
    assert (
        len(n) == m["references_distinctes"]
        and sum(n.values()) == m["offres_distinctes"]
    )
    details = []
    stats = []
    for r, (metier, versant, d, cle) in sorted(t.items()):
        if n[r] == 1:
            details.append(
                dict(
                    cle=cle,
                    metier=metier,
                    versant=versant,
                    jours="" if d is None else d,
                )
            )
    for metier in sorted(METIERS):
        for versant in sorted(VERSANTS):
            g = [
                x for x in details if x["metier"] == metier and x["versant"] == versant
            ]
            v = [x["jours"] for x in g if x["jours"] != ""]
            q = quantiles(v, n=4, method="inclusive") if len(v) >= 20 else [""] * 3
            stats.append(
                dict(
                    metier=metier,
                    versant=versant,
                    references=len(g),
                    dates=len(v),
                    q1=q[0],
                    mediane=q[1],
                    q3=q[2],
                    plus_60_j=sum(x > 60 for x in v),
                    embauches="non observées",
                )
            )
    ecrire("offres23.csv", details)
    ecrire("emploi23.csv", stats)
    print(len(t), len(details))


if __name__ == "__main__":
    produire()
