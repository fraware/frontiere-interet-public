"""Contrôle du rapprochement judiciaire sur l'édition mensuelle du Conseil d'État."""

import csv, re
import hashlib, sys, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from scripts.echantillons import ecrire

URL = "https://opendata.justice-administrative.fr/DTA/2025/08/TA_202508.zip"
MEMBRE = "TA75/DTA_2514863_20250822.xml"
SHA = "2c0412a061acdbd51bb65fdd4dc021be5b82f7ee4b307fd4cf5f43357499cbca"


def tableaux(b):
    if hashlib.sha256(b).hexdigest() != SHA:
        raise ValueError("décision différente")
    xml = ET.fromstring(b)
    if (
        xml.findtext("Dossier/Numero_Dossier") != "2514863"
        or xml.findtext("Dossier/Code_Juridiction") != "TA75"
    ):
        raise ValueError("juridiction")
    for n, fragments in [
        (
            1,
            [
                "Sogethec",
                "2022-2022 T 04154",
                "facture n° 240102432",
                "2 janvier 2024",
                "26 800,60",
                "réglée le 27 mai 2024 à hauteur de 17 824",
                "3 juin 2024",
                "27 426,94",
                "16 octobre 2024",
            ],
        ),
        (6, ["20 juin 2025", "1 459, 24", "1 158, 38"]),
        (7, ["23 mai et 3 juin 2025", "3 370, 34", "5 968, 70", "103, 83", "171, 28"]),
    ]:
        (p,) = [
            x.text for x in xml.iter("p") if (x.text or "").startswith(str(n) + ". ")
        ]
        if not all(s in p for s in fragments):
            raise ValueError(n)
    for n, poste, piece, emission, brut, regle, jour, mandat in [
        (
            1,
            "tranche optionnelle 1",
            "240102432",
            "2024-01-02",
            2680060,
            1782400,
            "2024-05-27",
            "",
        ),
        (
            1,
            "solde",
            "décompte accepté",
            "2024-06-03",
            2742694,
            2742694,
            "2024-10-16",
            "",
        ),
        (7, "garantie optionnelle", "", "", "", 337034, "", "2025-05-23"),
        (7, "garantie ferme", "", "", "", 596870, "", "2025-06-03"),
        (6, "intérêts et recouvrement sur solde", "", "", "", 115838, "", "2025-06-20"),
        (
            7,
            "intérêts et recouvrement sur garantie optionnelle",
            "",
            "",
            "",
            10383,
            "",
            "2025-06-20",
        ),
        (
            7,
            "intérêts et recouvrement sur garantie ferme",
            "",
            "",
            "",
            17128,
            "",
            "2025-06-20",
        ),
    ]:
        yield dict(
            acheteur="Ville de Paris",
            marche="2022-2022 T 04154",
            entreprise="Sogethec",
            poste=poste,
            piece=piece,
            date_piece=emission,
            brut_centimes=brut,
            regle_centimes=regle,
            date_reglement=jour,
            mandat=mandat,
            point=n,
            xml=MEMBRE,
            sha256=SHA,
            source=URL,
        )


PARIS = "https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/liste-des-marches-de-la-collectivite-parisienne/exports/csv"


def relier(b, p):
    reg = list(tableaux(b))
    ident = re.sub("[ -]", "", reg[0]["marche"])
    with p.open(encoding="utf-8-sig", newline="") as f:
        (ville,) = [
            r for r in csv.DictReader(f, delimiter=";") if r["num_marche"] == ident
        ]
    if (
        ville["fournisseur_nom"] != reg[0]["entreprise"].upper()
        or "LACROIX PARIS 20" not in ville["objet_du_marche"]
        or ville["fournisseur_siret"] != "51765203800020"
    ):
        raise ValueError(ident)
    return [
        dict(**r, identifiant=ident, siret=ville["fournisseur_siret"], registre=PARIS)
        for r in reg
    ]


if __name__ == "__main__":
    with zipfile.ZipFile(sys.argv[1]) as z:
        ecrire("reglements32.csv", relier(z.read(MEMBRE), Path(sys.argv[2])))
