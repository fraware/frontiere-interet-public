"""Conserver les écarts entre paiements rapportés et déclarations. Aucun solde déduit."""

from pathlib import Path
from decimal import Decimal
import csv, json, sys
from xml.etree import ElementTree as ET
from scripts.echantillons import lire, ecrire

# Hypothèses d'identité à examiner, y compris les homonymes écartés.
CAS = {
    "2300504": (
        "",
        "410335855",
        "État, Vezins. TERELIAN porte le sigle VCT. Marché de 2016, service acheteur non isolé.",
    ),
    "2301771": (
        "263000176",
        "480937366",
        "Centre hospitalier, matériel informatique du 8 mars 2021.",
    ),
    "2302327": ("214001513", "821273851", "Lesgor, rechercher la plâtrerie du lot 8."),
    "2303231": (
        "216902569",
        "434015871",
        "Les autres lots de médiathèque ne suffisent pas.",
    ),
    "2107001": (
        "287500078",
        "393206735 478040561",
        "Marché Antea antérieur à 2014, sous-traitance à vérifier.",
    ),
    "2401775": (
        "200008712",
        "",
        "Entreprise occultée. Lot 1 de peinture avant septembre 2017.",
    ),
    "2506474": (
        "",
        "304476047",
        "Ministère, site de Bourgoin-Jallieu. Les travaux de crèche sont exclus.",
    ),
    "2203525": (
        "265613349",
        "394907463",
        "Lot 10 Riantec, autre périmètre que la maîtrise d’œuvre.",
    ),
    "2506668": (
        "212800882",
        "447754086 398521070",
        "Même groupement, mêmes écoles, montant discordant. Voir 2506670.",
    ),
    "2204151": ("215901182", "810102509", "Restaurant scolaire de Busigny, lot 1."),
    "2303055": (
        "222702292",
        "345250815",
        "Collège Le Hameau à Bernay, lot électricité.",
    ),
    "2500766": (
        "229850003",
        "790182786",
        "Rang 143911 de 2019 notifié en 2023, postérieur au bon de 2020.",
    ),
    "2600142": (
        "262000094",
        "790184675",
        "Rejets aqueux du centre hospitalier, bon individuel.",
    ),
    "2302450": (
        "243300316",
        "443422605",
        "Verdi Sud Ouest aujourd’hui. Dénomination et contrat de 2015 à confirmer.",
    ),
    "2300701": (
        "200045342",
        "",
        "CIMON, société informatique du 94 écartée. Pas de lien établi avec le mandataire CNIM.",
    ),
    "2301738": (
        "216004275",
        "402917009 525520227",
        "Quatre autres candidats mairie au 24 avril 2019, aucun au nom attendu.",
    ),
}


def cent(v):
    z = Decimal(str(v)) * 100
    if z != int(z):
        raise ValueError(v)
    return int(z)


def lecture(p):
    return " ".join(" ".join(ET.parse(p).getroot().itertext()).split())


def sorties(d):
    registre = {}
    for x in lire("editions29.csv"):
        f = d / "identites" / (x["nom"] + "l")
        for l in f.open():
            y = json.loads(l)
            k = (y["edition"], y["rang"])
            if k in registre or k[0] != x["nom"] or not 1 <= k[1] <= int(x["total"]):
                raise ValueError(k)
            registre[k] = y

    def ancien(i):
        return registre["decp-2019.json", i]["ligne"]

    for i in [288434, 451197]:
        r = ancien(i)
        if (str(r["id"]), cent(r["montant"]), r["dateNotification"]) != (
            "2020012300",
            62074000,
            "2020-06-12",
        ):
            raise ValueError(i)
    if set(registre["decp-2019.json", 451197]["entreprises"]) != {
        "447754086",
        "398521070",
    }:
        raise ValueError("groupement")
    for n in ("2506668", "2506670"):
        s = lecture(d / "finance" / f"DTA_{n}_20260220.xml")
        if not all(
            x in s
            for x in [
                "Guintoli",
                "VRD 78",
                "29 mai 2020",
                "560 395,40",
                "380 395,40",
                "180 000",
                "28 019,77",
                "9 000",
            ]
        ):
            raise ValueError(n)
    for n, (a, b, m) in CAS.items():
        candidats = [
            f"{e}/{i}"
            for (e, i), x in registre.items()
            if x["acheteur"] == a and set(b.split()).intersection(x["entreprises"])
        ]
        yield dict(
            dossier=n,
            acheteur_candidat=a,
            titulaires_candidats=b,
            croisements=" | ".join(candidats),
            niveau="probable avec écart" if n == "2506668" else "ouvert",
            reserve=m,
        )


def montants(d):
    with (d / "finance/paris.csv").open(encoding="utf-8-sig", newline="") as f:
        (p,) = [
            x
            for x in csv.DictReader(f, delimiter=";")
            if x["num_marche"] == "20222022T04154"
            and x["fournisseur_siret"] == "51765203800020"
        ]
    plafond = cent(p["montant_max"])
    (r,) = [x for x in lire("liaisons34.csv") if x["dossier"] == "2514863"]
    national = cent(r["montant_declare"])
    versements = lire("reglements32.csv")
    garantie = sum(
        int(x["regle_centimes"])
        for x in versements
        if x["poste"].startswith("garantie")
    )
    interets = sum(
        int(x["regle_centimes"]) for x in versements if x["mandat"] == "2025-06-20"
    )
    for ville, objet, a, b in [
        ("Paris", "Plafond municipal moins montant DECP", plafond, national),
        ("Paris", "Demande de garantie moins deux libérations", 933905, garantie),
        (
            "Paris",
            "Garantie simulée à 6 % du plafond moins libérations",
            (plafond * 6 + 50) // 100,
            garantie,
        ),
        ("Paris", "Mandat du 20 juin moins trois postes indiqués", 145924, interets),
        (
            "Châteaudun",
            "DECP moins marché rapporté par les deux jugements",
            62074000,
            56039540,
        ),
        (
            "Châteaudun",
            "Marché rapporté moins répartition",
            56039540,
            38039540 + 18000000,
        ),
        (
            "Châteaudun",
            "Indemnité réclamée moins répartition",
            2801977,
            1901977 + 900000,
        ),
        (
            "Touraine",
            "Notification du comité moins montant DECP",
            131579325,
            cent(
                next(x for x in lire("liaisons34.csv") if x["dossier"] == "2502490")[
                    "montant_declare"
                ]
            ),
        ),
    ]:
        yield dict(
            acheteur=ville,
            controle=objet,
            a_centimes=a,
            b_centimes=b,
            ecart_centimes=a - b,
        )


if __name__ == "__main__":
    d = Path(sys.argv[1])
    ecrire("examens35.csv", list(sorties(d)))
    ecrire("montants35.csv", list(montants(d)))
