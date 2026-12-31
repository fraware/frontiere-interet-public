"""Ne compter qu’une première consultation observée par composante."""

from scripts.echantillons import lire, ecrire
from scripts.suivi_sepia import normaliser
from collections import defaultdict, Counter


def recurrences():
    rows = [r for y in range(2023, 2026) for r in lire(f"notices{y}.csv")]
    groupes = defaultdict(list)
    noms = defaultdict(list)
    for r in rows:
        groupes[r["groupe"]].append(r)
    ecartes = {"écarté", "à arbitrer", "indécis"}
    for g in groupes.values():
        consultations = sorted(
            (
                r
                for r in g
                if r["stade"] == "consultation" and r["lecture"] not in ecartes
            ),
            key=lambda r: (r["date"], r["id"]),
        )
        if not consultations:
            continue
        t = consultations[0]
        a = normaliser(t["acheteur"])
        if a:
            noms[a, t["secteur"]].append(t)
    for (a, s), l in sorted(noms.items()):
        ans = sorted({r["exercice"] for r in l})
        if len(ans) < 2:
            continue
        yield dict(
            acheteur=a,
            secteur=s,
            exercices=" ".join(ans),
            consultations=" ".join(r["id"] for r in l),
            dates=" ".join(r["date"] for r in l),
            groupes=len(l),
            avec_resultat=sum(
                any(z["stade"] == "résultat" for z in groupes[r["groupe"]]) for r in l
            ),
        )


if __name__ == "__main__":
    rr = list(recurrences())
    print(Counter(len(r["exercices"].split()) for r in rr))
    ecrire("retours.csv", rr)
