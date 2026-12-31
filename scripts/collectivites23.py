"""Reconstituer la part théorique non couverte par le forfait, sans imputation budgétaire."""

from scripts.echantillons import lire, ecrire

# Rapport 26 ROD2-18, annexe 6, tableaux du chapitre 3.1.2 et pages 74-75.
COLLEGES = {
    "Poligny": (
        "Jura",
        371,
        "Deux sauteuses et trois chariots entièrement financés par le département",
    ),
    "Imphy": ("Nièvre", 326, "Aide FranceAgriMer exclue du financement départemental"),
    "Belfort": (
        "Territoire de Belfort",
        330,
        "Rénovation complète de la restauration financée par le département en 2020",
    ),
    "Quetigny": (
        "Côte-d’Or",
        200,
        "Règle générale de renouvellement lourd, dotation à 85 %",
    ),
    "Pouilly-en-Auxois": (
        "Côte-d’Or",
        200,
        "Règle générale de renouvellement lourd, dotation à 85 %",
    ),
}
LYCEES = {
    "Besançon": "Site Labbé, opération de réhabilitation annoncée à 9 M€, sans ventilation annuelle",
    "Sens": "Site équipé par la Région en 2019, distributeurs de yaourt hors financement régional",
}


def produire():
    for r in lire("repas20.csv"):
        ville = r["etablissement"].split(", ")[1]
        c, t, n = COLLEGES.get(
            ville,
            (
                "Bourgogne-Franche-Comté",
                381,
                LYCEES.get(ville, "règle régionale, charges individuelles non isolées"),
            ),
        )
        montant = r["cout_estime_eur"]
        from decimal import Decimal

        v = int(Decimal(montant.replace(",", ".")) * 100) if montant else ""
        yield dict(
            etablissement=r["etablissement"],
            collectivite=c,
            cout_estime_centimes=v,
            forfait_4j_2025_centimes=t,
            non_couvert_indicatif_centimes=v - t if v else "",
            financement=n,
            charges_directes_executees_eur="",
            source="https://program-evaluation.ccomptes.fr/sites/default/files/2026-06/BFR2026-18.pdf#page=74",
        )


if __name__ == "__main__":
    ecrire("collectivites23.csv", list(produire()))
