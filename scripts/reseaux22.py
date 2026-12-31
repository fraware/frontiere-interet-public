"""Conserver deux côtés par paire et chaque pièce examinée, y compris les exclusions."""

from scripts.attributions15 import extraction
from scripts.echantillons import lire, ecrire
from pathlib import Path
import json, sys, hashlib
from collections import defaultdict

TEXTES = {
    "22-9674": ["URBAVAR"],
    "23-142059": ["Urbavar"],
    "24-24343": ["Mont Blanc Materiaux"],
    "23-4399": ["GROUPEMENT ECHO TP", "AUDE TP"],
    "24-4627": ["SATELEC"],
    "25-2882": ["Seip Ile De France"],
    "25-65648": ["Societe A. Legros Et Cie"],
}


def champs(d):
    if isinstance(d, list):
        for v in d:
            yield from champs(v)
    if isinstance(d, dict):
        for k, v in d.items():
            if k in (
                "LIEU_EXEC_LIVR",
                "lieuExecution",
                "LIEU_PRINCIPAL",
                "cac:RealizedLocation",
                "QUANTITE",
            ):
                yield k + " " + str(v)
            else:
                yield from champs(v)


def lire_avis(p, k):
    b = (p / "bo" / (k + ".json")).read_bytes()
    d = json.loads(b)
    if d["idweb"] != k:
        raise ValueError(k)
    return d, hashlib.sha256(b).hexdigest()


def produire(p):
    c = defaultdict(set)
    a = []
    b = []
    for r in lire("pistes22.csv"):
        c[r["consultation"]].add(r["candidat"])
    for r in json.loads((p / "inverse").read_text()):
        for k in r["annonce_lie"]:
            c[k].add(r["idweb"])
    for pair in lire("perimetres21.csv"):
        for cote, h in [("origine", "initial_sha"), ("retour", "retour_sha")]:
            k = pair[cote]
            d, v = lire_avis(p, k)
            if v != pair[h]:
                raise ValueError(k)
            res = []
            noms = []
            for j in sorted(c[k]):
                z, g = lire_avis(p, j)
                ref = k in (z["annonce_lie"] or [])
                retenu = (
                    ref
                    and z["nature"] == "ATTRIBUTION"
                    and d["dateparution"] < z["dateparution"] <= "2026-09-30"
                )
                t = []
                m = ""
                if retenu:
                    res.append(j)
                    lots = list(extraction(z))
                    if lots:
                        t = [
                            l["lot"] + " " + l["titulaires"]
                            for l in lots
                            if l["titulaires"]
                        ]
                        m = "liens de lots"
                    elif z["titulaire"]:
                        t = z["titulaire"]
                        m = "champ publié"
                    elif j in TEXTES:
                        t = TEXTES[j]
                        m = "complément textuel"
                        assert all(x in z["donnees"] for x in t)
                    elif '"SANS_SUITE"' in z["donnees"]:
                        m = "sans suite"
                    else:
                        m = "à instruire"
                    noms.extend(t)
                a.append(
                    dict(
                        avis=k,
                        resultat=j,
                        nature=z["nature"],
                        date=z["dateparution"],
                        reference=int(ref),
                        retenu=int(retenu),
                        lecture=m,
                        titulaires=" | ".join(t),
                        sha256=g,
                    )
                )
            b.append(
                dict(
                    paire=pair["origine"],
                    cote=cote,
                    avis=k,
                    objet=pair["objet"],
                    departement=pair[
                        (
                            "departement_initial"
                            if cote == "origine"
                            else "departement_retour"
                        )
                    ],
                    perimetre=" | ".join(
                        dict.fromkeys(
                            " ".join(t.split())
                            for t in champs(json.loads(d["donnees"]))
                        )
                    ),
                    resultats=" | ".join(res),
                    mentions=" | ".join(noms),
                )
            )
    ecrire("decisions22.csv", a)
    ecrire("territoires22.csv", b)


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
