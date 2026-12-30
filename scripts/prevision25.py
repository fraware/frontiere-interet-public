"""Rejeu à J+180 sur les séries publiées, sans calculer d'alerte sur les cas ambigus."""

from scripts.echantillons import lire, ecrire
from scripts.suivi_sepia import normaliser
from scripts.durees21 import cible
from scripts.notifications25 import noms
from pathlib import Path
from datetime import date, timedelta
from collections import defaultdict
from decimal import Decimal
import sys, json, hashlib, subprocess, re

# Contrôle manuel des dénominations et des changements de périmètre, avant calcul des scores.
EXCLUS = set(
    "130001902 200010650 200039865 200053551 200067825 200069037 210401972 217803675 243400520 246600324 247700594 453335069 881680623".split()
)


def identites(p):
    for k in sorted({x["acheteur"][:9] for x in lire("notifications25.csv")}):
        url = "https://recherche-entreprises.api.gouv.fr/search?q=" + k + "&per_page=1"
        if not (p / k).exists():
            subprocess.run(
                ["curl", "-fsSL", "--retry", "1", url, "-o", str(p / k)], check=True
            )
        b = (p / k).read_bytes()
        z = json.loads(b)["results"]
        nom = z[0]["nom_complet"] if z and z[0]["siren"] == k else ""
        if not nom and k not in EXCLUS:
            raise ValueError(k)
        yield dict(
            siren=k,
            nom=nom,
            concordance=int(k not in EXCLUS),
            source=url,
            sha256=hashlib.sha256(b).hexdigest(),
        )


def fonction(s):
    t = normaliser(s)
    for k, v in [
        ("eclairage", "eclairage public"),
        ("assainissement", "assainissement|curage"),
        ("eau potable", "eau potable"),
        ("electricite", "electri"),
        ("recharge", "bornes de recharge"),
    ]:
        if re.search(v, t):
            return k
    return "autres réseaux"


def notes(p):
    a = {x["resultat"]: x for x in lire("attributions25.csv")}
    c = {x["avis"]: x for x in lire("contrats24.csv")}
    empreintes = {x["avis"]: x["sha256"] for x in lire("previsions22.csv")}
    for x in lire("notifications25.csv"):
        r = a[x["resultat"]]
        k = r["origine"]
        b = (p / "bo" / (k + ".json")).read_bytes()
        if hashlib.sha256(b).hexdigest() != empreintes[k]:
            raise ValueError(k)
        q = json.loads(b)
        jour = date.fromisoformat(c[k]["publication"]) + timedelta(days=180)
        motifs = []
        if x["acheteur"][:9] in EXCLUS:
            motifs.append("acheteur")
        if not noms(r["titulaire"]) & noms(x["titulaire"]):
            motifs.append("titulaire")
        if fonction(q["objet"]) != fonction(x["objet"]):
            motifs.append("fonction")
        if not (
            c[k]["publication"] < x["notification"] <= x["publication"] <= str(jour)
            and c[k]["publication"] < r["date"] <= str(jour)
        ):
            motifs.append("chronologie")
        mois = Decimal(x["duree"] or "0")
        if mois != int(mois) or not 12 <= mois <= 48:
            motifs.append("durée")
        yield dict(
            origine=k,
            rang=x["rang"],
            acheteur=q["nomacheteur"],
            fonction=fonction(q["objet"]),
            date_analyse=jour,
            notification=x["notification"],
            mois=int(mois),
            reserve=" | ".join(motifs),
        )


def previsions(t):
    g = defaultdict(set)
    for x in t:
        if not x["reserve"]:
            g[x["origine"]].add((x["notification"], x["mois"]))
    for x in lire("contrats24.csv"):
        if not x["prolongee"]:
            continue
        k = x["avis"]
        r = g[k]
        d = date.fromisoformat(x["publication"])
        if len(r) == 1:
            notif, m = next(iter(r))
            n = date.fromisoformat(notif)
            fin = cible(n, m)
            # Une anticipation fixe d'un trimestre laisse le temps de relancer.
            # Quand durée de base et durée notifiée concordent, tester toutes les options.
            prolong = int(x["prolongee"]) if m == int(x["base"]) else m
            z = cible(n, prolong) - timedelta(days=90)
            if d + timedelta(days=270) <= z <= d + timedelta(
                days=1553
            ) and fin <= d + timedelta(days=1553):
                yield dict(
                    avis=k,
                    origine=d,
                    notification=n,
                    fin=fin,
                    anticipee=fin - timedelta(days=90),
                    options=z,
                    reference=x["cible_prolongee"],
                    fixe=cible(d, 36),
                    observe=x["observe"],
                )


def scores(t):
    for periode in ("ensemble", "2019-2020", "2021-2022"):
        v = [
            x
            for x in t
            if periode == "ensemble"
            or (str(x["origine"]) < "2021") == (periode == "2019-2020")
        ]
        for regle in ("fin", "anticipee", "options", "reference", "fixe"):
            ecarts = [
                abs(
                    (
                        date.fromisoformat(str(x[regle]))
                        - date.fromisoformat(x["observe"])
                    ).days
                )
                for x in v
                if x["observe"]
            ]
            yield dict(
                periode=periode,
                regle=regle,
                alertes=len(v),
                retours=len(ecarts),
                **{f"justes_{h}j": sum(e <= h for e in ecarts) for h in (30, 90, 180)},
            )


if __name__ == "__main__":
    p = Path(sys.argv[1])
    ecrire("acheteurs25.csv", list(identites(p)))
    t = list(notes(p))
    ecrire("filtre25.csv", t)
    v = list(previsions(t))
    ecrire("previsions25.csv", v)
    ecrire("scores25.csv", list(scores(v)))
