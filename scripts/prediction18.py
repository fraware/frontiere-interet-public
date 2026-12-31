"""Origines glissantes, parution BOAMP initiale avec échéance de réponse."""

from scripts.annee import (
    MOTIFS,
    VARIANTES,
    normaliser,
    journee,
    BASE,
    date,
    timedelta,
    re,
)
from scripts.prevision17 import proche
from scripts.echantillons import ecrire
from collections import defaultdict


def extraire():
    filtres = {s: re.compile(m + "|" + VARIANTES[s]) for s, m in MOTIFS.items()}
    obs = defaultdict(lambda: defaultdict(dict))
    j = date(2019, 10, 1)
    while j < date(2026, 10, 1):
        for r in journee(BASE, j)[0]:
            if (
                r["etat_avis"] != "INITIAL"
                or not r.get("date_limite_reponse")
                or r["date_limite_reponse"][:10] < str(j)
            ):
                continue
            a = normaliser(r["acheteur"] or "")
            t = normaliser(r["objet"] or "")
            for s, m in filtres.items():
                if a and m.search(t):
                    obs[j.year - int(j.month < 10)][a, s].setdefault(t, r["id"])
        j += timedelta(days=1)
    return obs


def evaluer(obs):
    train = []
    for y in range(2019, 2025):
        test = []
        for (a, s), items in sorted(obs[y].items()):
            futurs = obs[y + 1].get((a, s), {})
            hits = [
                v for t, v in futurs.items() if any(proche(u, t, 0.6) for u in items)
            ]
            n = len(items)

            def score(rows):
                return round((1 + sum(x["retour"] for x in rows)) / (2 + len(rows)), 8)

            test.append(
                dict(
                    coupure=f"{y+1}-10-01",
                    acheteur=a,
                    secteur=s,
                    avis=" ".join(items.values()),
                    nombre=n,
                    retour=int(bool(hits)),
                    temoins=" ".join(hits),
                    nul=0,
                    global_lisse=score(train),
                    secteur_lisse=score([x for x in train if x["secteur"] == s]),
                    frequence=score([x for x in train if (x["nombre"] > 1) == (n > 1)]),
                )
            )
        if train:
            yield from test
        train.extend(test)


if __name__ == "__main__":
    rows = list(evaluer(extraire()))
    ecrire("prediction18.csv", rows)
    scores = []
    for c in sorted({r["coupure"] for r in rows}):
        cas = [x for x in rows if x["coupure"] == c]
        scores.append(
            dict(
                coupure=c,
                n=len(cas),
                retours=sum(x["retour"] for x in cas),
                **{
                    m: round(sum((x[m] - x["retour"]) ** 2 for x in cas) / len(cas), 8)
                    for m in ["nul", "global_lisse", "secteur_lisse", "frequence"]
                },
            )
        )
    ecrire("scores18.csv", scores)
