"""Comparer les bases du rapport CRC 26 ROD2-18. Montants en centimes."""

from scripts.echantillons import lire, ecrire

# Transcription de la synthèse p. 64 et des fiches de l'annexe par établissement.
# Les montants des fiches sont ceux publiés, sans correction de périmètre.
FICHES = {
    "Poligny": (
        260,
        256,
        None,
        "repère départemental de structure 160 par repas, base 2023",
    ),
    "Imphy": (240, 240, 19774610, "répartition tarifaire collégien, charges 49"),
    "Belfort": (
        233,
        233,
        14215387,
        "viabilisation 45 et ensemble personnel et investissements 564",
    ),
    "Luxeuil-les-Bains": (252, 252, None, "tableau 4, budget prévisionnel distinct"),
    "Sens": (270, 270, 44542184, "coût établissement 470"),
    "Besançon": (299, 295, 84678527, "deux sites, coût établissement 299"),
    "Dijon": (268, 268, 31016500, "montant à l’euro"),
    "Autun": (279, 279, 19283500, "coût établissement 555"),
    "Lons-le-Saunier": (268, 268, 18682300, "53465 repas sur la fiche"),
    "Quetigny": (255, 286, 16721700, "60479 repas sur la fiche"),
    "Pouilly-en-Auxois": (242, 242, 8240900, "34538 repas sur la fiche"),
}


def produire():
    for r in lire("repas20.csv"):
        n = int(r["repas"])
        a = int(r["achats_ttc_centimes"])
        c = int(r["denrees_publie_centimes"])
        t, f, v, note = FICHES[r["etablissement"].split(", ")[1]]
        # Pour une moyenne arrondie au centime, demi-centime supérieur exclu.
        bas = ((2 * c - 1) * n + 1) // 2 - a
        haut = ((2 * c + 1) * n - 1) // 2 - a
        yield dict(
            etablissement=r["etablissement"],
            repas=n,
            achats=a,
            moyenne_annexe6=c,
            synthese_p64=t,
            repere_fiche=f,
            montant_fiche=v if v else "",
            variation_min=bas,
            variation_max=haut,
            zero_compatible=int(bas <= 0 <= haut),
            note=note,
            source=r["source"],
        )


if __name__ == "__main__":
    ecrire("couts22.csv", list(produire()))
