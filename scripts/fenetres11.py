"""Trois exercices consécutifs et calendriers administratifs."""

from scripts.annee import MOTIFS, VARIANTES, journee, BASE, normaliser
from scripts.echantillons import lire, ecrire, GEL
from collections import Counter, defaultdict
from datetime import date, timedelta
from calendar import monthrange
import re


def observer():
    filtres = [
        (n, s, re.compile(m))
        for n, d in [("initial", MOTIFS), ("extension", VARIANTES)]
        for s, m in d.items()
    ]
    vus = set()
    groupes = defaultdict(set)
    compte = Counter()
    ids = {r["id"]: r for r in lire("avis_annuels.csv")}
    for y in range(2023, 2026):
        j = date(y, 10, 1)
        rows = []
        while j < date(y + 1, 10, 1):
            avis, _ = journee(BASE, j)
            compte[str(j)[:7]] += len(avis)
            for r in avis:
                k = r["id"]
                if k in vus:
                    raise ValueError(k)
                vus.add(k)
                objet = normaliser(r["objet"] or "")
                for n, s, m in filtres:
                    if m.search(objet):
                        a = normaliser(r["acheteur"] or "").strip()
                        if a:
                            groupes[a, s].add(y)
                        rows.append(
                            dict(
                                id=k,
                                date=str(j),
                                secteur=s,
                                filtre=n,
                                acheteur=r["acheteur"],
                                objet=r["objet"],
                                classement=ids.get(k, {}).get(
                                    "classement", "non instruit"
                                ),
                                source="https://www.boamp.fr/pages/avis/?q=idweb:" + k,
                            )
                        )
                        break
            j += timedelta(days=1)
        if y == 2025 and {r["id"]: r["secteur"] for r in rows} != {
            k: r["secteur"] for k, r in ids.items()
        }:
            raise ValueError("écart annuel")
        print(
            y,
            len(rows),
            sum(v for k, v in compte.items() if f"{y}-10" <= k <= f"{y+1}-09"),
            Counter(r["secteur"] for r in rows),
        )
        ecrire(f"signaux{y}.csv", rows)
    print(len(vus), Counter(map(len, groupes.values())))
    ecrire(
        "recurrence.csv",
        [
            dict(acheteur=a, secteur=s, exercices=" ".join(map(str, sorted(v))))
            for (a, s), v in sorted(groupes.items())
            if len(v) > 1
        ],
    )
    ecrire("volumes.csv", [dict(mois=k, avis=v) for k, v in sorted(compte.items())])


def ajouter(d, n):
    y, m = divmod(d.year * 12 + d.month - 1 + n, 12)
    return date(y, m + 1, min(d.day, monthrange(y, m + 1)[1]))


def devenir():
    suites = []
    suivi = []
    for r in lire("cohorte.csv"):
        d = date.fromisoformat(r["construction"])
        phases = sorted(
            (date.fromisoformat(p[:10]), p[11:])
            for p in r["phases"].split(" | ")
            if p[:10] <= GEL
        )
        if r["nouveau_jalon"] == "inconnu":
            plus = [(j, p) for j, p in phases if j.isoformat() > r["jour365"]]
            suites.append(
                dict(
                    id=r["id"],
                    construction=d,
                    jour365=r["jour365"],
                    premier=plus[0][1] if plus else "inconnu",
                    delai_jours=(plus[0][0] - d).days if plus else "",
                    dernier=plus[-1][1] if plus else "inconnu",
                    date_dernier=plus[-1][0] if plus else "",
                    fiche=r["fiche"],
                )
            )
        for n in (3, 6, 12, 24):
            j = ajouter(d, n)
            obs = [(t, p) for t, p in phases if t <= j]
            suivi.append(
                dict(
                    id=r["id"],
                    mois=n,
                    echeance=j,
                    dernier_jalon_connu=obs[-1][1] if str(j) <= GEL else "censuré",
                    date_jalon=obs[-1][0] if str(j) <= GEL else "",
                    epreuve_autonome="non observée",
                    fiche=r["fiche"],
                )
            )
    print(Counter(r["dernier"] for r in suites))
    ecrire("apres365.csv", suites)
    ecrire("horizons.csv", suivi)


if __name__ == "__main__":
    devenir()
    observer()
