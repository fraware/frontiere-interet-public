"""Traitement local des retours. Aucune réponse individuelle publiée."""

import csv, sys, json
from collections import Counter
from decimal import Decimal
from scripts.echantillons import lire


def lecture(rows):
    attendus = {r["id"]: r["objet"] for r in lire("sondage.csv")}
    codes = {
        "IA",
        "Santé",
        "Géomatique",
        "Recharge",
        "Télérelève",
        "hors périmètre",
        "indéterminé",
    }
    result = {}
    for r in rows:
        k = r["id"]
        if (
            k in result
            or k not in attendus
            or r["objet"] != attendus[k]
            or r["domaine"] not in codes
            or not r["motif"].strip()
        ):
            raise ValueError(k)
        result[k] = r["domaine"]
    if result.keys() != attendus.keys():
        raise ValueError("Lecture incomplète")
    return result


def comparer(a, b):
    x, y = lecture(a), lecture(b)
    c = Counter((x[k], y[k]) for k in x)
    total = len(x)
    accord = sum(n for (i, j), n in c.items() if i == j)
    hasard = sum(v * Counter(y.values())[k] for k, v in Counter(x.values()).items())
    return dict(
        n=total,
        accords=accord,
        kappa=(
            (accord * total - hasard) / (total**2 - hasard)
            if hasard != total**2
            else None
        ),
        a_arbitrer=sorted(
            k for k in x if x[k] != y[k] or "indéterminé" in (x[k], y[k])
        ),
    )


def cout(r):
    """Coût brut jusqu'à la date d'observation, y compris les tentatives inabouties."""
    if r["etat"] not in ("autonome", "en cours", "arrêt") or not r["piece"].strip():
        raise ValueError("Justificatif ou état absent")
    vals = [
        Decimal(r[k])
        for k in (
            "heures_agent",
            "taux_agent",
            "heures_tuteur",
            "taux_tuteur",
            "formation_hors_salaires",
            "secours",
            "reprises",
        )
    ]
    if any(not v.is_finite() or v < 0 for v in vals):
        raise ValueError("Montant ou volume invalide")
    h, t, g, u, f, s, a = vals
    return (h * t + g * u + f + s + a).quantize(Decimal("0.01"))


def charger(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=";"))


if __name__ == "__main__":
    if len(sys.argv) == 3:
        print(json.dumps(comparer(charger(sys.argv[1]), charger(sys.argv[2]))))
    elif len(sys.argv) == 2:
        rows = charger(sys.argv[1])
        if not rows:
            raise ValueError("Aucune observation")
        for r in rows:
            print(r["episode"], r["etat"], cout(r))
    else:
        raise SystemExit("Indiquer un registre de coûts ou deux lectures")
