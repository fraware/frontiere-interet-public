"""Rechercher des rapprochements DECP. L'égalité de mots n'est jamais une certification."""

from scripts.echantillons import lire, ecrire
from scripts.suivi_sepia import normaliser
from collections import defaultdict
from pathlib import Path
from datetime import date
import json, sys, hashlib

URL = "https://static.data.gouv.fr/resources/donnees-essentielles-de-la-commande-publique-fichiers-consolides/20260808-022147/decp-2019.json"
SHA = "e90c89c663dd958b269320d3f11de903a1eff5b1"


def mots(s):
    return {w for w in normaliser(str(s or "")).split() if len(w) >= 3}


def noms(s):
    return mots(s) - set(
        "sas sarl entreprise entreprises societe groupe groupement france eaux travaux publics mandataire agence etablissement soc compagnies services compagnie eau reseaux".split()
    )


def pieces(p):
    ids = {x["avis"]: x for x in lire("contrats24.csv") if x["prolongee"]}
    for k in sorted(
        {
            x["idweb"]
            for x in json.loads((p / "marches").read_text())
            if x["nature"] == "ATTRIBUTION"
        }
    ):
        b = (p / "lies" / (k + ".json")).read_bytes()
        d = json.loads(b)
        if d["idweb"] != k or d["nature"] != "ATTRIBUTION":
            raise ValueError(k)
        for i in sorted(ids.keys() & set(d["annonce_lie"])):
            yield dict(
                origine=i,
                resultat=k,
                date=d["dateparution"],
                titulaire=" | ".join(d["titulaire"] or []),
                objet=d["objet"],
                sha256=hashlib.sha256(b).hexdigest(),
            )


def chercher(p, t):
    import ijson

    with (p / "national").open("rb") as f:
        if hashlib.file_digest(f, "sha1").hexdigest() != SHA:
            raise ValueError(URL)
    index = defaultdict(set)
    for i, x in enumerate(t):
        for w in noms(x["titulaire"]):
            index[w].add(i)
    with (p / "national").open("rb") as f:
        for rang, d in enumerate(ijson.items(f, "marches.item"), 1):
            notif = str(d.get("dateNotification") or "")
            if not "2019-10-01" <= notif < "2024" or not d.get("objet"):
                continue
            fournisseurs = " | ".join(
                str(z.get("denominationSociale") or "")
                for z in d.get("titulaires") or []
                if isinstance(z, dict)
            )
            candidats = set().union(*(index.get(w, set()) for w in noms(fournisseurs)))
            if not candidats:
                continue
            v = mots(d["objet"])
            for i in sorted(candidats):
                r = t[i]
                if (
                    abs(
                        (
                            date.fromisoformat(notif[:10])
                            - date.fromisoformat(r["date"])
                        ).days
                    )
                    > 180
                ):
                    continue
                u = mots(r["objet"])
                if len(u & v) < 3 or len(u & v) < 0.6 * len(u | v):
                    continue
                yield dict(
                    origine=r["origine"],
                    resultat=r["resultat"],
                    rang=rang,
                    acheteur=d.get("acheteur.id"),
                    marche=d.get("id"),
                    notification=notif,
                    publication=d.get("datePublicationDonnees"),
                    duree=d.get("dureeMois"),
                    titulaire=fournisseurs,
                    objet=d["objet"],
                    montant=d.get("montant"),
                )


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = list(pieces(p))
    ecrire("attributions25.csv", t)
    ecrire("notifications25.csv", list(chercher(p, t)))
