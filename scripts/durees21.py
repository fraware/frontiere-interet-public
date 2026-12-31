"""Tester une règle de calendrier sans utiliser le second avis pour choisir le délai."""

from scripts.echantillons import lire, ecrire
from pathlib import Path
import calendar, json, re, sys
from datetime import date


def duree(notice):
    # Filtre documentaire sur des champs structurés. Ces champs peuvent viser un lot.
    valeurs = {
        int(n) * (12 if unite == "AN" else 1)
        for unite, n in re.findall(r'"DUREE_(AN|MOIS)"\s*:\s*"?(\d+)', notice)
    }
    candidats = sorted(m for m in valeurs if 12 <= m <= 48)
    return (
        (max(candidats), "durée structurée maximale")
        if candidats
        else (36, "repli conventionnel")
    )


def cible(d, mois):
    a, b = divmod(d.month - 1 + mois, 12)
    return date(
        d.year + a, b + 1, min(d.day, calendar.monthrange(d.year + a, b + 1)[1])
    )


def produire(p):
    for i, x in enumerate(lire("retours_bruts21.csv")):
        raw = json.loads((p / (x["origine"] + ".json")).read_bytes())
        if raw["idweb"] != x["origine"]:
            raise ValueError(x)
        m, origine = duree(raw["donnees"])
        d = date.fromisoformat(x["publication"])
        prev = cible(d, m)
        obs = date.fromisoformat(x["date_retour"])
        yield dict(
            panel="principal" if i < 50 else "complément",
            avis=x["origine"],
            regle=origine,
            mois=m,
            prevision=prev,
            retour=x["retour"],
            observe=obs,
            erreur_j=(obs - prev).days,
            erreur_36_mois_j=(obs - cible(d, 36)).days,
        )


if __name__ == "__main__":
    ecrire("durees21.csv", list(produire(Path(sys.argv[1]))))
