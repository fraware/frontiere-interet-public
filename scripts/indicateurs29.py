"""Continuité déclarée aux bornes d'un intervalle et concordance des parcours."""

import json
from collections import Counter
from datetime import datetime, timedelta
from scripts.mesures28 import comparer, developper
from scripts.echantillons import DOSSIER, ecrire

D = DOSSIER / "observations29"
date = datetime.fromisoformat


def bilan(a, b, minutes):
    t, u = map(date, [a["fin"], b["fin"]])
    if not t < u or a["parc"] != b["parc"] or not a["points"] or minutes <= 0:
        raise ValueError("Périmètre")
    codes = {"en_service": "S", "hors_service": "H"}
    c = Counter()
    for x, y in zip(a["points"], b["points"], strict=True):
        k = comparer(x, y, t, u)
        if k == "apres_lecture":
            if max(t - date(x[0]), u - date(y[0])) > timedelta(minutes=minutes):
                k = "ancien"
            elif x[1] in codes and y[1] in codes:
                k = codes[x[1]] + codes[y[1]]
            else:
                k = "autre"
        c[k] += 1
    n = len(a["points"])
    m = sum(c[k] for k in ("SS", "SH", "HS", "HH"))

    def ratio(a, b):
        return round(a / b, 6) if b else ""

    return dict(
        debut=a["fin"],
        fin=b["fin"],
        minutes=minutes,
        court=int(u - t <= timedelta(hours=2)),
        parc=n,
        eligibles=m,
        **{
            k: c[k]
            for k in "SS SH HS HH ancien autre absent date_invalide sans_reference regression repete contradiction plus_recent".split()
        },
        couverture=ratio(m, n),
        deux_service=ratio(c["SS"], m),
        maintien=ratio(c["SS"], c["SS"] + c["SH"]),
        borne_basse=ratio(c["SS"], n),
        borne_haute=ratio(c["SS"] + n - m, n),
    )


def comparer_postes(data):
    for poste, x in data:
        if date(x["fin"]) < date(x["instant"]):
            raise ValueError(poste)
        autres = [
            y
            for p, y in data
            if p != poste
            and y["cible"] == x["cible"]
            and y["entree"] == x["entree"]
            and abs(date(x["instant"]) - date(y["instant"])) <= timedelta(minutes=5)
        ]
        etat = (
            "réussi"
            if x["etat"] == "contrôlé"
            else (
                "discordant"
                if any(y["etat"] == "contrôlé" for y in autres)
                else "échec partagé à vérifier" if autres else "isolé à vérifier"
            )
        )
        yield dict(
            poste=poste,
            service=x["service"],
            instant=x["instant"],
            fin=x["fin"],
            etat=etat,
            autres_postes=len({p for p, y in data if y in autres}),
        )


def produire():
    t = []
    for p in (DOSSIER / "instantanes28/etats.json", *sorted(D.glob("irve*.json"))):
        t.extend(developper(json.loads(p.read_bytes())))
    ecrire(
        "continuite29.csv",
        [bilan(a, b, m) for a, b in zip(t, t[1:]) for m in (30, 60, 120)],
    )
    postes = json.loads((D / "distant.json").read_bytes())
    postes["local"] = [
        x for f in sorted(D.glob("local*.json")) for x in json.loads(f.read_bytes())
    ]
    ecrire(
        "parcours29.csv",
        list(comparer_postes([(p, x) for p, r in postes.items() for x in r])),
    )


if __name__ == "__main__":
    produire()
