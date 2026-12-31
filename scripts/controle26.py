"""Contrôle séparé des calculs publiés, depuis les identifiants et les dates."""

from datetime import datetime, date, timedelta
from decimal import Decimal
import json, hashlib
from scripts.echantillons import DOSSIER, lire
from scripts.irve23 import parc


def exiger(condition, message):
    if not condition:
        raise ValueError(message)


def verifier():
    for nom, h in json.loads((DOSSIER / "gel26.json").read_text()).items():
        exiger(hashlib.sha256((DOSSIER / nom).read_bytes()).hexdigest() == h, nom)
    # Reconstituer les instants en microsecondes à partir des âges décimaux.
    a, b = [
        datetime.fromisoformat(lire(f"age_source{i}.csv")[0]["instant"])
        for i in [25, 26]
    ]
    diff = (b - a) // timedelta(microseconds=1)
    t = lire("ages26.csv")
    messages = {
        x["point"]: datetime.fromisoformat(x["horodatage"])
        for x in lire("messages26.csv")
    }
    for x in t:
        k = x["point"]
        exiger((k in messages) == (x["statut"] == "daté"), k)
        if k in messages:
            exiger((b - messages[k]).total_seconds() == float(x["age_secondes"]), k)
    exiger([x["point"] for x in t] == list(parc(DOSSIER / "etats22.csv")), "ordre IRVE")
    for x, y in zip(lire("ages25.csv"), t, strict=True):
        exiger(x["point"] == y["point"], "identifiant IRVE")
        if x["age_secondes"] and y["age_secondes"]:
            delta = (
                Decimal(diff) / 1000000
                + Decimal(x["age_secondes"])
                - Decimal(y["age_secondes"])
            )
            exiger(delta == Decimal(y["variation_s"]), y["point"])
    for x in lire("fraicheur26.csv"):
        v = [
            y
            for y in t
            if x["reseau"] == "ensemble" or y["point"].startswith(x["reseau"])
        ]
        for h in (1, 6, 12, 24, 72):
            exiger(
                sum(Decimal(y["age_secondes"] or -1) >= h * 3600 for y in v)
                == int(x[f"au_moins_{h}h"]),
                x["reseau"],
            )
    avis = {x["avis"]: x for x in lire("avis26.csv")}
    for x in lire("candidats26.csv"):
        d, z = [date.fromisoformat(avis[x[k]]["date"]) for k in ("origine", "retour")]
        exiger(270 <= (z - d).days <= 1643 and z.isoformat() == x["date"], x["origine"])
    hist = lire("base26.csv")
    for x in lire("registre26.csv"):
        g = [y for y in hist if y["groupe"] == x["groupe"]]
        for nom, v in [("probabilite", g), ("reference", hist)]:
            exiger(
                abs(
                    Decimal(x[nom])
                    - Decimal(1 + sum(bool(y["retours"]) for y in v)) / (len(v) + 2)
                )
                <= Decimal("0.000000005"),
                x["siren"],
            )
    etab = {x["site"]: x for x in lire("charges24.csv")}
    for x in lire("sensibilite26.csv"):
        for k, r in [("bas", "min"), ("haut", "max")]:
            exiger(
                Decimal(x["plafond_" + k + "_eur"]) * 10000
                == 45 * int(x["hypothese_pct"]) * int(etab[x["site"]]["repas_" + r]),
                x["site"],
            )
    for x in lire("finances26.csv"):
        exiger(not x["preuve_reglement"], x["seao"])
    print("Gel, âges, appariements, fréquences et scénarios concordants.")


if __name__ == "__main__":
    verifier()
