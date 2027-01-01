"""Intervalles de première visibilité dans deux flux. Aucune interpolation."""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys, json
from scripts.conservation32 import manifeste
from scripts.continuite32 import IDF, extraire
from scripts.echantillons import DOSSIER, ecrire, lire
from scripts.sondes30 import vague


def progression(avant, apres):
    commun = avant.keys() & apres.keys()
    return dict(
        communs=len(commun),
        avances=sum(avant[i][0] < apres[i][0] for i in commun),
        reculs=sum(avant[i][0] > apres[i][0] for i in commun),
        entrees=len(apres) - len(commun),
        sorties=len(avant) - len(commun),
    )


def couverture(t, debut, jours=7):
    """Nombre de quarts d'heure UTC avec au moins une paire complète dans le créneau."""
    if debut.tzinfo != timezone.utc or debut != debut.replace(
        hour=0, minute=0, second=0, microsecond=0
    ):
        raise ValueError("minuit UTC")
    v = set()
    for a, b in zip(t[::2], t[1::2], strict=True):
        if (a["flux"], b["flux"]) != ("amont", "national"):
            raise ValueError("paire")
        i, j = [
            (datetime.fromisoformat(x) - debut) // timedelta(minutes=15)
            for x in (a["debut"], b["fin"])
        ]
        if i == j:
            v.add(i)
    for k in range(jours):
        n = sum(i in v for i in range(96 * k, 96 * k + 96))
        yield dict(
            jour=(debut + timedelta(days=k)).date().isoformat(),
            paires_par_quart=n,
            manquants=96 - n,
            complet=int(n == 96),
        )


def lire_flux(d, t):
    groupes = (*IDF, "FRS95", "FRS49")
    base = {
        x["point"]: (datetime.fromisoformat(x["national2"]), x["etat"])
        for x in lire("points31.csv")
        if x["national2"] and x["point"][:5] in groupes
    }
    avant = {}
    for x in t:
        flux = x["flux"]
        donnees = extraire(d / x["fichier"], x, set(base))
        for g in groupes:
            p = {i: r for i, r in donnees.items() if i.startswith(g)}
            k = (flux, g)
            precedent, ancien = avant.get(k, ("", {}))
            yield dict(
                fichier=x["fichier"],
                reseau=g,
                precedent=precedent,
                fin=x["fin"],
                effectif=len(p),
                dernier=max(y[0] for y in p.values()).isoformat() if p else "",
                **progression(ancien, p),
                avances_depuis_31=progression(
                    {i: r for i, r in base.items() if i.startswith(g)}, p
                )["avances"],
            )
            avant[k] = x["fin"], p


def postes():
    t = {}
    for k in ("local", "distant"):
        x = json.loads((DOSSIER / f"observations33/{k}.json").read_bytes())
        if x["avant"]["asn"] != x["apres"]["asn"] or not x["avant"]["asn"]:
            raise ValueError("origine instable")
        t[k] = x
    if len({a["avant"]["asn"] for a in t.values()}) != 2:
        raise ValueError("réseau commun")
    return list(vague({k: x["mesure"]["parcours"] for k, x in t.items()}))


if __name__ == "__main__":
    d = Path(sys.argv[1])
    t = list(manifeste(d))
    if len(t) != 16:
        raise ValueError("périmètre")
    ecrire("visibilite33.csv", list(lire_flux(d, t)))
    ecrire("originaux33.csv", t)
    ecrire(
        "couverture33.csv",
        list(couverture(t, datetime(2026, 12, 26, tzinfo=timezone.utc))),
    )
    ecrire("postes33.csv", postes())
