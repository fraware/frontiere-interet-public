"""Recherche explicite de récurrences fonctionnelles. Les scores ne prouvent pas la continuité."""

from scripts.suivi_sepia import normaliser
from scripts.echantillons import lire, ecrire
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
import json, re, sys

SECTEURS = {
    "eclairage": r"eclairage public|signalisation lumineuse",
    "recharge": r"bornes? de recharge|\birve\b",
    "eau": r"eau potable|\baep\b",
    "assainissement": r"assainissement|reseaux? humides?|eaux usees|eaux pluviales",
}
ACTES = {
    "entretien": r"entretien|maintenance|curage|nettoyage|reparation",
    "exploitation": r"exploitation|gestion|surveillance|supervision",
    "travaux": r"travaux|renouvellement|rehabilitation|extension|remplacement|construction",
    "controle": r"controle|inspection|diagnostic|etude|maitrise d oeuvre",
    "fourniture": r"fourniture|acquisition",
}
STOP = set(
    "des une pour dans avec par sur aux les commune ville marche accord cadre lot lots mise reseau reseaux annee annees public publics service services concernant territoire prestations travaux".split()
)


def acheteur(s):
    t = normaliser(s or "")
    if t.startswith(("commune de ", "mairie de ", "ville de ")):
        t = "commune " + t.split(" ", 2)[2]
    return t


def signature(s):
    t = normaliser(s or "")
    sect = {k for k, v in SECTEURS.items() if re.search(v, t)}
    actes = {k for k, v in ACTES.items() if re.search(v, t)}
    mots = {w for w in t.split() if len(w) >= 3 and w not in STOP and not w.isdigit()}
    return sect, actes, mots


def score(a, b):
    u, v, m = a
    x, y, n = b
    if not u & x or not v & y or len(m & n) < 3:
        return 0
    return round(
        (
            len(u & x) / len(u | x)
            + len(v & y) / len(v | y)
            + 2 * len(m & n) / len(m | n)
        )
        / 4,
        6,
    )


def admissible(r):
    return bool(
        r["date_limite_reponse"]
        and r["date_limite_reponse"][:10] > r["date_parution"]
        and r["etat_avis"] == "INITIAL"
        and not re.search(
            r"\b(relance|infructueux|rectificatif|annulation)\b",
            normaliser(r["objet"] or ""),
        )
    )


def charger(p):
    index = defaultdict(list)
    sources = {}
    for x in map(json.loads, p.open()):
        if admissible(x):
            k = acheteur(x["acheteur"])
            if not k:
                continue
            sources[x["id"]] = x
            index[k].append(
                (date.fromisoformat(x["date_parution"]), x, signature(x["objet"]))
            )
    return sources, index


def historique(p):
    src, index = charger(p)
    for x in lire("contrats24.csv"):
        k = x["avis"]
        r = src[k]
        d = date.fromisoformat(r["date_parution"])
        a = signature(r["objet"])
        if not a[0] or not a[1]:
            continue
        for z, b, t in index[acheteur(r["acheteur"])]:
            if not 270 <= (z - d).days <= 1643:
                continue
            v = score(a, t)
            if v < 0.55:
                continue
            yield dict(
                origine=k,
                retour=b["id"],
                date=z,
                acheteur=r["acheteur"],
                initial=" ".join(r["objet"].split()),
                suivant=" ".join(b["objet"].split()),
                identique=int(normaliser(r["objet"]) == normaliser(b["objet"])),
                score=v,
                empreinte_jour=b["sha"],
            )


if __name__ == "__main__":
    import csv

    p = Path(sys.argv[1])
    t = list(historique(p / "reseaux"))
    with (p / "paires26").open("w") as f:
        w = csv.DictWriter(f, fieldnames=t[0].keys(), delimiter=";")
        w.writeheader()
        w.writerows(t)
    ecrire("candidats26.csv", [x for x in t if x["score"] >= 0.85])
