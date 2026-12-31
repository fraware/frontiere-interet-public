"""Comparer les dénominations seulement lorsque les deux résultats sont reliés."""

from scripts.echantillons import lire, ecrire

NOTES = {
    "20-99110": (
        "nom repris",
        "16 communes au retour, adresse seule au départ pour le lieu",
    ),
    "20-140847": (
        "groupement cité aux deux dates",
        "lieux précisés par commande au retour",
    ),
    "20-105159": ("variation typographique", "code territorial puis Megève"),
    "19-167946": ("abréviation possible", "code territorial puis Saint-Raphaël"),
    "20-127235": ("noms différents", "code territorial puis adresse à Viroflay"),
    "20-118122": (
        "noms différents",
        "contrôles et inspections, détail renvoyé aux commandes",
    ),
    "21-81919": (
        "recouvrement partiel",
        "deux mentions au départ, un lot relié au retour",
    ),
    "20-38201": ("nom repris", "même code territorial FRF31"),
    "21-137340": ("nom repris", "code territorial puis adresse à Pierrefeu"),
}


def produire():
    t = lire("territoires22.csv")
    for a, b in zip(t[::2], t[1::2], strict=True):
        assert a["paire"] == b["paire"]
        if a["mentions"] and b["mentions"]:
            lecture, lieu = NOTES[a["paire"]]
            yield dict(
                origine=a["avis"],
                retour=b["avis"],
                resultat_initial=a["resultats"],
                resultat_retour=b["resultats"],
                avant=a["mentions"],
                apres=b["mentions"],
                lecture=lecture,
                perimetre=lieu,
                equipements_identiques="non établi",
            )


if __name__ == "__main__":
    ecrire("appariements22.csv", list(produire()))
