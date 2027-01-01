"""Comparer des règles économiques sans modifier le registre prospectif."""

from fractions import Fraction
from scripts.echantillons import lire, ecrire


def choix(n, k, m, j, cout, gain):
    if not (
        0 < m <= n and 0 <= j <= m and 0 <= k - j <= n - m and cout >= 0 and gain > 0
    ):
        raise ValueError("cas invalide")
    # Une étiquette passée éventuellement erronée. Les bornes englobent les
    # deux modèles, pas l'incertitude d'échantillonnage.
    p = [
        Fraction(1 + max(0, min(s + d, t)), t + 2)
        for t, s in ((n, k), (m, j))
        for d in (-1, 1)
    ]
    a, b = min(p), max(p)
    return (
        (
            "instruire"
            if a * gain > cout
            else "écarter" if b * gain < cout else "abstention"
        ),
        a,
        b,
    )


def bilan(gain=5000, simple=75, multiple=150):
    groupes = {a["avis"]: a["groupe"] for a in lire("base26.csv")}
    for r in lire("rares27.csv"):
        g = groupes[r["avis"]]
        cout = {"simple": simple, "multiple": multiple}[g]
        n, k, m, j = [
            int(r[x]) for x in ("n", "positifs", "n_groupe", "positifs_groupe")
        ]
        decision, a, b = choix(n, k, m, j, cout, gain)
        actions = {
            "sélective": decision,
            "tous": "instruire",
            "aucun": "écarter",
            "global": "instruire" if (k + 1) * gain > (n + 2) * cout else "écarter",
            "groupe": "instruire" if (j + 1) * gain > (m + 2) * cout else "écarter",
        }
        for nom, action in actions.items():
            y = int(r["y"])
            yield dict(
                avis=r["avis"],
                ouverture=r["ouverture"],
                groupe=g,
                gain=gain,
                cout=cout,
                strategie=nom,
                bas=str(a),
                haut=str(b),
                decision=action,
                observe=y,
                net=(gain * y - cout) if action == "instruire" else 0,
            )


def synthese():
    for gain in (2500, 5000, 7500, 10000):
        t = list(bilan(gain))
        for nom in sorted({x["strategie"] for x in t}):
            v = [x for x in t if x["strategie"] == nom]
            selection = [x for x in v if x["decision"] == "instruire"]
            abst = [x for x in v if x["decision"] == "abstention"]
            yield dict(
                gain=gain,
                strategie=nom,
                total=len(v),
                instructions=len(selection),
                abstentions=len(abst),
                evenements=sum(x["observe"] for x in selection),
                evenements_abstention=sum(x["observe"] for x in abst),
                depense=sum(x["cout"] for x in selection),
                net=sum(x["net"] for x in v),
            )


if __name__ == "__main__":
    ecrire("seuils32.csv", list(synthese()))
    ecrire("decisions32.csv", [x for x in bilan() if x["strategie"] == "sélective"])
