"""Décisions de rapprochement explicites. Une réédition ne crée pas un marché."""

from scripts.echantillons import lire, ecrire
from pathlib import Path
import json, sys

ACCORDS = {
    "2514863": (
        "21750001600019",
        "51765203800020",
        "2022-06-24",
        "151654.71",
        "20222022T04154",
        "direct",
        "Référence complète et école Lacroix. Le suffixe seul donne aussi le rang 297241 de 2026, autre année et autre titulaire.",
    ),
    "2502490": (
        "20008510800013",
        "34535118300578",
        "2022-04-26",
        "1315793.25",
        "22003T03",
        "direct",
        "Lot 3, station GNC, notification et titulaire concordants. Quatre publications regroupées.",
    ),
    "2217394": (
        "25750007400030",
        "53882248700020",
        "2017-11-07",
        "48824750.64",
        "1791055",
        "marché principal",
        "Notification et référence du Syctom. IHOL mandataire, Ebhys premier rang, Néos second rang.",
    ),
    "2203922": (
        "21260281700018",
        "84822369900028",
        "2021-05-06",
        "75611.18",
        "203166",
        "probable",
        "Désamiantage Saint-Nicolas. Engagement le 5 mai. Deux références distinctes et un seul lot présumé.",
    ),
}
RESERVES = {
    "2300504": "Vezins · groupement engagé en décembre 2016, couverture historique incertaine",
    "2301771": "Com Network · vérifier le centre hospitalier, les 200 fixes et 50 portables ensemble",
    "2302327": "Nottelet · lot 8 à Lesgor, 18 146,91 HT, autres acheteurs à exclure",
    "2303231": "Vaulx · autres lots de médiathèque dont le rang 9316 de 2019, titulaire incompatible avec Coveris",
    "2107001": "Sondages · sous-traitance UNISOL, rechercher le marché Antea de 2012 sous la dénomination STIF",
    "2401775": "Acoua · entreprise anonymisée, lot peinture, paiement de 2017",
    "2506474": "Chanut · lot 3A du tribunal de Bourgoin-Jallieu, engagement janvier 2021",
    "2203525": "Artbat · isoler le lot 10 à Riantec du marché de maîtrise d’œuvre",
    "2506668": "Guintoli et VRD 78 · deux écoles, 560 395,40 HT, résiliation",
    "2204151": "Busigny · restaurant scolaire lot 1, vérifier le nom développé Bâtiment Fabien Marquand",
    "2303055": "Bernay · lot électricité 660 000 HT, homonymies de sites et autres travaux de Poullain",
    "2500766": "Mayotte · bon de janvier 2020, numéro de facture distinct de la référence du marché",
    "2600142": "Bastia · centre hospitalier et rejets aqueux, commande individuelle",
    "2302450": "Bordeaux · 150155R notifié en novembre 2015, couverture historique incertaine",
    "2300701": "ILEVA · CNIM mandataire en décembre 2018, distinguer la société de projet et la facture",
    "2301738": "Mortefontaine · mairie, Artisal, avril 2019, ne pas confondre les communes homonymes",
}


def rapprocher(d):
    liens = []
    for ed in lire("editions29.csv"):
        p = d / ed["nom"].replace(".json", ".jl")
        for s in p.open():
            x = json.loads(s)
            r = x["ligne"]
            for n, (a, b, date, m, ref, _, _) in ACCORDS.items():
                if (
                    x["siret"] == a
                    and ref in str(r["id"])
                    and r.get("dateNotification") == date
                    and b in str(r.get("titulaires"))
                    and str(r["montant"]) == m
                ):
                    liens.append(
                        dict(
                            dossier=n,
                            edition=x["edition"],
                            rang=x["rang"],
                            reference=r["id"],
                            acheteur=a,
                            titulaire_declare=b,
                            notification=date,
                            montant_declare=m,
                            objet=r["objet"].strip(),
                            source=ed["lien"],
                        )
                    )
    decisions = []
    for x in lire("justice33.csv"):
        k = x["dossier"]
        l = [y for y in liens if y["dossier"] == k]
        if bool(l) != (k in ACCORDS):
            raise ValueError(k)
        niveau, motif = ACCORDS[k][-2:] if l else ("non résolu", RESERVES[k])
        decisions.append(
            dict(
                dossier=k,
                acheteur=x["acheteur"],
                entreprise=x["entreprise"],
                niveau=niveau,
                declarations=len(l),
                motif=motif,
                point_paiement=x["point"],
                source=x["source"],
            )
        )
    return decisions, liens


if __name__ == "__main__":
    a, b = rapprocher(Path(sys.argv[1]))
    ecrire("examens34.csv", a)
    ecrire("liaisons34.csv", b)
