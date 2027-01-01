"""Identification partielle sur parc fermé. Les absences peuvent dépendre de l'état."""

import csv, hashlib, json, sys
from datetime import datetime
from pathlib import Path
from math import ceil, floor
from fractions import Fraction
from scripts.technique30 import DOSSIER, ecrire, lire, parc, developper, lectures

date = datetime.fromisoformat
IDF = ("FRS77", "FRY03", "FRSIP")


def bornes(s, h, u, delta=1, erreurs=0):
    """Nombres extrêmes en service. Restriction sur la proportion des manquants
    relativement à la proportion déclarée (avant correction des erreurs)."""
    if any(type(x) != int or x < 0 for x in (s, h, u, erreurs)) or not 0 <= delta <= 1:
        raise ValueError("paramètres")
    n = s + h
    a, b = 0, u
    if n and u:
        p = Fraction(s, n)
        a = max(0, ceil((p - Fraction(delta)) * u))
        b = min(u, floor((p + Fraction(delta)) * u))
    if a > b:
        raise ValueError("hypothèse incompatible avec les effectifs entiers")
    return max(0, s - erreurs) + a, min(n, s + erreurs) + b


def sensibilite(ids, d, fin):
    for age in (1, 6, 24, 48):
        for delta in (100, 25, 10):
            for g in sorted({i[:5] for i in ids}):
                pop = [i for i in ids if i.startswith(g)]
                etats = [
                    d[i][1]
                    for i in pop
                    if i in d and 0 <= (fin - d[i][0]).total_seconds() <= age * 3600
                ]
                s, h = etats.count("en_service"), etats.count("hors_service")
                u = len(pop) - s - h
                # Très faible support ou petit reliquat : aucune restriction.
                borne = Fraction(delta, 100) if min(s + h, u) >= 10 else 1
                a, b = bornes(s, h, u, borne)
                yield dict(
                    fin=fin.isoformat(),
                    heures=age,
                    ecart=delta,
                    reseau=g,
                    parc=len(pop),
                    service=s,
                    hors=h,
                    inconnu=u,
                    restreint=int(borne < 1),
                    bas=a,
                    haut=b,
                )


def delais():
    ids = parc(DOSSIER / "etats22.csv")
    t = (
        list(
            developper(json.loads((DOSSIER / "instantanes28/etats.json").read_bytes()))
        )
        + lectures()
    )
    for i, x, y in zip(ids, t[2]["points"], t[3]["points"], strict=True):
        if i[:5] not in IDF or not x or not y:
            continue
        avant, apres = date(x[0]), date(y[0])
        if apres < avant:
            raise ValueError(i)
        if apres == avant:
            continue
        yield dict(
            point=i,
            ancien=avant.isoformat(),
            nouveau=apres.isoformat(),
            absence=t[2]["fin"],
            presence=t[3]["fin"],
            min_s=max(0, floor((date(t[2]["fin"]) - apres).total_seconds())),
            max_s=ceil((date(t[3]["fin"]) - apres).total_seconds()),
        )


def extraire(p, x, ids):
    if (
        p.stat().st_size != int(x["octets"])
        or hashlib.sha256(p.read_bytes()).hexdigest() != x["sha256"]
    ):
        raise ValueError(p)
    d = {}
    with p.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            i = r["id_pdc_itinerance"]
            if i not in ids:
                continue
            if i in d:
                raise ValueError(i)
            d[i] = (date(r["horodatage"]), r["etat_pdc"])
    return d


def analyse(root):
    ids = parc(DOSSIER / "etats22.csv")
    base = {
        x["point"]: date(x["national2"]) for x in lire("points31.csv") if x["national2"]
    }
    lignes = []
    for x in lire("originaux32.csv"):
        if x["flux"] not in ("national", "amont"):
            continue
        fin = date(x["fin"])
        d = extraire(
            root / x["fichier"],
            x,
            set(ids) | {i for i in base if i.startswith("FRS95")},
        )
        if x["flux"] == "amont":
            amont = d
        for g in (*IDF, "FRS95", "FRS49", "FRBFC", "FRS14"):
            p = {i for i in d if i.startswith(g) and (i in ids or g == "FRS95")}
            if not p:
                continue
            u = p & base.keys()
            dernier = max(d[i][0] for i in p)
            lignes.append(
                dict(
                    fichier=x["fichier"],
                    fin=x["fin"],
                    reseau=g,
                    presents=len(p),
                    communs=len(u),
                    avance=sum(d[i][0] > base[i] for i in u),
                    recul=sum(d[i][0] < base[i] for i in u),
                    dernier=dernier.isoformat(),
                    retard_s=floor((fin - dernier).total_seconds()),
                    accord_amont=(
                        sum(amont.get(i) == d[i] for i in p)
                        if x["flux"] == "national"
                        else ""
                    ),
                )
            )
    if x["flux"] != "national":
        raise ValueError("paire incomplète")
    return lignes, list(sensibilite(ids, d, fin))


if __name__ == "__main__":
    a, b = analyse(Path(sys.argv[1]))
    ecrire("retards32.csv", a)
    ecrire("disponibilite32.csv", b)
    ecrire("delais32.csv", list(delais()))
