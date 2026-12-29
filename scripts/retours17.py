"""Étude rétrospective. Séparer le dépistage sectoriel des répétitions fonctionnelles."""

from collections import defaultdict, Counter
from scripts.echantillons import lire, ecrire
from scripts.registre15 import corpus
from scripts.suivi_sepia import normaliser


def liens():
    d = {r["id"]: r for r in corpus()}
    f = {r["id"]: r["fonction"] for r in lire("fonctions17.csv")}
    for r in lire("retours.csv"):
        dernier = {}
        for k in r["consultations"].split():
            a = d[k]
            prior = dernier.get(f[k], "")
            yield dict(
                id=k,
                acheteur=r["acheteur"],
                secteur=r["secteur"],
                date=a["date"],
                fonction=f[k],
                precedent=prior,
                objet=" ".join(a["objet"].split()),
                source=a["source"],
            )
            dernier[f[k]] = k


def observations():
    # Les dates et les identifiants de procédure sont ceux disponibles sur chaque avis.
    obs = defaultdict(lambda: defaultdict(set))
    for r in corpus():
        if r["stade"] != "consultation":
            continue
        nom = normaliser(r["acheteur"])
        if nom:
            obs[nom, r["secteur"]][int(r["exercice"])].add(r["procedure"] or r["id"])
    return obs


def prevoir():
    obs = observations()

    def echantillon(y):
        for key, ann in sorted(obs.items()):
            if ann.get(y):
                yield key, len(ann[y]), int(bool(ann.get(y + 1, set()) - ann[y]))

    train = list(echantillon(2023))
    for (a, s), n, v in echantillon(2024):
        similaires = [z for _, m, z in train if (m >= 2) == (n >= 2)]
        yield dict(
            acheteur=a,
            secteur=s,
            procedures=n,
            retour=v,
            probabilite=round((sum(similaires) + 1) / (len(similaires) + 2), 8),
            reference=round((sum(z for _, _, z in train) + 1) / (len(train) + 2), 8),
        )


def scores(rows):
    for k in ["reference", "probabilite"]:
        yield dict(
            modele=k,
            effectif=len(rows),
            observes=sum(int(r["retour"]) for r in rows),
            attendus=round(sum(float(r[k]) for r in rows), 3),
            brier=round(
                sum((float(r[k]) - int(r["retour"])) ** 2 for r in rows) / len(rows), 7
            ),
        )


if __name__ == "__main__":
    t = list(prevoir())
    ecrire("retours17.csv", list(liens()))
    ecrire("previsions17.csv", t)
    ecrire("scores17.csv", list(scores(t)))
