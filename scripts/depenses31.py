"""Décomposer la variation du coût unitaire à périmètre comptable constant."""

from fractions import Fraction
from scripts.echantillons import lire, ecrire


def decomposer():
    c = [x for x in lire("repas30.csv") if x["commune"] == "Cordemais"]
    t = {
        "électricité": (3796564, 4215991),
        "eau": (128282, 99639),
        "bâtiment": (539612, 897499),
        "alimentation": (11778850, 10501231),
        "personnel": (48658120, 51353713),
        "autres": (5294204, 3481517),
    }
    for j, x in enumerate(c):
        if sum(v[j] for v in t.values()) != int(x["charges_centimes"]) or t[
            "personnel"
        ][j] != int(x["personnel_centimes"]):
            raise ValueError(x)
    a, b = (Fraction(1, int(x["repas"])) for x in c)
    for k, (u, v) in t.items():
        charge = (v - u) * (a + b) / 2
        volume = (b - a) * (u + v) / 2
        if charge + volume != v * b - u * a:
            raise ValueError(k)
        yield dict(
            poste=k,
            centimes_2024=u,
            centimes_2025=v,
            par_repas_2024=round(float(u * a), 6),
            par_repas_2025=round(float(v * b), 6),
            effet_depense_ct=round(float(charge), 6),
            effet_volume_ct=round(float(volume), 6),
            source=c[0]["source"],
        )


def harmoniser():
    """Centimes par repas. Laisser vide ce qui ne peut être séparé."""
    for r in lire("repas30.csv"):
        c = r["commune"]
        detail = {}
        if c == "Cordemais":
            d = {x["poste"]: x["par_repas_" + r["exercice"]] for x in decomposer()}
            detail = dict(
                aliments=d["alimentation"],
                personnel=d["personnel"],
                eau_electricite=d["eau"] + d["électricité"],
                entretien=d["bâtiment"],
                divers=d["autres"],
            )
        if c.startswith("Château-Gontier"):
            (a,) = [
                x
                for x in lire("repas29.csv")
                if x["annee"] == r["exercice"]
                and r["perimetre"].startswith(x["niveau"])
            ]
            detail = {
                k: int(a[k])
                for k in ("administration", "production", "service", "entretien")
            }
        if c == "Mûrs-Erigné":
            detail = dict(production_service=930, divers=108)
        if c == "Montpellier":
            detail = dict(production=400, divers=800)
        if detail and round(sum(detail.values())) != int(r["centimes"]):
            raise ValueError(c)
        yield dict(
            **r,
            **{
                k: detail.get(k, "")
                for k in (
                    "aliments",
                    "personnel",
                    "eau_electricite",
                    "entretien",
                    "administration",
                    "production",
                    "service",
                    "production_service",
                    "divers",
                )
            },
            recalculable=int(bool(r["charges_centimes"] and r["repas"])),
        )


if __name__ == "__main__":
    ecrire("charges31.csv", list(decomposer()))
    ecrire("perimetres31.csv", list(harmoniser()))
