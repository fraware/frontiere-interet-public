"""Geler une prévision par unité légale. Événement mesurable dans les archives BOAMP."""

from scripts.fonctions26 import acheteur, charger, signature, score
from scripts.echantillons import lire, ecrire
from pathlib import Path
from datetime import date, timedelta
from collections import defaultdict
import hashlib, json, sys

SEUIL = 0.85


def evenement(titre, borne, liste):
    a = signature(titre)
    return sorted(
        {
            b["id"]
            for d, b, s in liste
            if abs((d - borne).days) <= 90 and score(a, s) >= SEUIL
        }
    )


def historique(p):
    src, index = charger(p / "reseaux")
    for x in lire("contrats24.csv"):
        if not x["prolongee"]:
            continue
        r = src[x["avis"]]
        a = signature(r["objet"])
        if not a[0] or not a[1] or len(a[2]) < 3:
            continue
        d = date.fromisoformat(x["cible_prolongee"]) - timedelta(days=90)
        if d + timedelta(days=90) > date(2026, 9, 30):
            continue
        z = index[acheteur(r["acheteur"])]
        ids = evenement(r["objet"], d, z)
        yield dict(
            avis=x["avis"],
            publication=r["date_parution"],
            centre=d,
            groupe="multiple" if len(a[1]) > 1 else "simple",
            observe=int(bool(ids)),
            retours=" ".join(ids),
        )


def taux(t, k):
    v = [int(x["observe"]) for x in t if k == "ensemble" or k == x["groupe"]]
    return round((sum(v) + 1) / (len(v) + 2), 8)


def geler(p, t):
    vus = set()
    for i, n, m, fin, siret, contrat, titre, dispo in sorted(
        map(json.loads, (p / "futur").open()), key=lambda r: (r[3], r[0])
    ):
        a = signature(titre)
        k = siret[:9]
        if k in vus or not a[0] or not a[1] or len(a[2]) < 3:
            continue
        b = (p / k).read_bytes()
        u = next((x for x in json.loads(b)["results"] if x["siren"] == k), None)
        if not u:
            continue
        nom = u.get("nom_raison_sociale") or u["nom_complet"]
        cible = date.fromisoformat(fin) - timedelta(days=90)
        debut = cible - timedelta(days=90)
        if debut < date(2027, 1, 1):
            continue
        groupe = "multiple" if len(a[1]) > 1 else "simple"
        yield dict(
            siren=k,
            acheteur=nom,
            cle=acheteur(nom),
            rang=i,
            contrat=contrat,
            objet=titre,
            notification=n,
            publication=dispo,
            mois=m,
            centre=cible,
            debut=debut,
            fin=fin,
            groupe=groupe,
            probabilite=taux(t, groupe),
            reference=taux(t, "ensemble"),
            annuaire_sha256=hashlib.sha256(b).hexdigest(),
        )
        vus.add(k)


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = list(historique(p))
    ecrire("base26.csv", t)
    ecrire("registre26.csv", list(geler(p, t)))
