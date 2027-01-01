"""Dates d'actes et d'effet, sans inférer une prise de fonction individuelle."""

from datetime import date
from scripts.echantillons import lire, ecrire


def delais():
    t = lire("nominations29.csv")
    dates = [
        "2022-11-08",
        "2022-11-03",
        "2022-11-03",
        "2023-11-22",
        "2023-11-17",
        "2023-11-17",
    ] + ["2024-11-18"] * 3
    for i, (x, debut) in enumerate(zip(lire("flux30.csv"), dates, strict=True)):
        if i == 4:
            x["ouverture"] = (
                "https://www.economie.gouv.fr/files/files/directions_services/cge/arrete-ouverture-CI2024-jo.pdf#page=1"
            )
        if i == 6:
            x["ouverture"] = (
                "https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000050613295"
            )
        u = [a for a in t if a["source"] == x["decret"] and a["voie"] == x["voie"]]
        if len(u) != int(x["nommes_an_suivant"]):
            raise ValueError(x)
        jours = effet = decision = retard = ""
        if u:
            ((effet, decision),) = {(a["effet"], a["decret"]) for a in u}
            jours = (date.fromisoformat(decision) - date.fromisoformat(debut)).days
            retard = (date.fromisoformat(decision) - date.fromisoformat(effet)).days
        yield dict(
            **x,
            arrete=debut,
            decision=decision,
            effet=effet,
            jours_au_decret=jours,
            decret_moins_effet=retard,
            prise_de_poste="",
        )


if __name__ == "__main__":
    ecrire("delais31.csv", list(delais()))
