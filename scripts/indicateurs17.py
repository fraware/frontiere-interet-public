"""Concentration des présences par lot. Aucune hypothèse de dépense égale."""

from collections import defaultdict, Counter
from fractions import Fraction
from scripts.echantillons import lire, ecrire


def concentration(lots):
    if not lots or not all(lots):
        raise ValueError("Lot vide ou inconnu")
    parts = Counter()
    for groupe in lots:
        for nom in groupe:
            parts[nom] += Fraction(1, len(lots) * len(groupe))
    h = sum(x * x for x in parts.values())
    return dict(
        lots=len(lots),
        noms=len(parts),
        hhi=str(h),
        equivalent=str(1 / h),
        maximum=str(max(parts.values())),
        lot_unique=sum(len(x) == 1 for x in lots),
    )


def couverture(essais, delai):
    """Bornes sur la fraction de fonctions qui résistent à un retrait simulé.
    Une valeur None est un essai manquant. Échec explicite représenté par +inf.
    """
    if (
        not essais
        or delai < 0
        or any(t is not None and (t < 0 or t != t) for t in essais)
    ):
        raise ValueError("Durées invalides")
    acquis = sum(t is not None and t <= delai for t in essais)
    return Fraction(acquis, len(essais)), Fraction(
        acquis + essais.count(None), len(essais)
    )


def sdec():
    for n in (2, 3):
        rows = [r for r in lire("continuite16.csv") if r["lot_b"]][:n]
        for col in ("avant", "apres"):
            yield dict(
                perimetre="strict" if n == 2 else "élargi",
                avis=rows[0]["avis_a" if col == "avant" else "avis_b"],
                **concentration([set(r[col].split(" | ")) for r in rows]),
            )


def par_lot():
    groups = defaultdict(set)
    for r in lire("identites17.csv"):
        groups[r["avis"], r["lot"]].add((r["nom"], r["siren"], r["qualification"]))
    for (a, l), g in sorted(groups.items()):
        ok = all(num and not q.startswith("candidat") for _, num, q in g)
        noms = {x[0] for x in g}
        yield dict(
            avis=a,
            lot=l,
            noms=len(noms),
            siren_si_complet=len({x[1] for x in g}) if ok else "",
            substitution_testee="inconnue",
        )


if __name__ == "__main__":
    ecrire("concentration17.csv", list(sdec()))
    ecrire("couverture17.csv", list(par_lot()))
