"""Recomposer les coûts de production et de livraison avec les deux dénominateurs."""

from decimal import Decimal as D
from scripts.echantillons import ecrire
from pathlib import Path
import hashlib, sys, subprocess, re

SOURCES = [
    (
        "Vienne",
        "2025-10/ARA202546",
        41,
        "c6440728cd939dfa4690d494e49f2a916c73ea109416864993b28198114031c4",
        366038,
        322503,
        "4.70",
        [
            "541 161,00",
            "18 686,00",
            "18 758,00",
            "69 816,00",
            "35 789,00",
            "15 160,55",
            "26 728,00",
            "37 549,54",
            "8 845,00",
            "769 697,00",
            "35 562,00",
            "40 704,00",
            "5 996,00",
        ],
        ["72 032", "17 702.79"],
    ),
    (
        "Dijon",
        "2026-11/BFR2026-34-35",
        74,
        "dbf40e7372a61cf50e9984e6219a05692347251e4fd1e4d4ae0c616c6d47077b",
        1212403,
        1204747,
        "5.37",
        ["3 672 085", "578 698", "1 755 316", "88 531"],
        ["12 822", "116 786", "277 897"],
    ),
]


def couts(p):
    for site, nom, page, h, n, m, affiche, prod, liv in SOURCES:
        url = "https://www.ccomptes.fr/sites/default/files/" + nom + ".pdf"
        f = p / (nom.split("/")[-1] + ".pdf")
        if not f.exists():
            subprocess.run(["curl", "-fsSL", url, "-o", str(f)], check=True)
        if hashlib.sha256(f.read_bytes()).hexdigest() != h:
            raise ValueError(nom)
        texte = (
            subprocess.check_output(["pdftotext", "-layout", str(f), "-"])
            .decode()
            .split("\f")
        )
        local = " ".join(texte[page - 1].split())
        for k in prod + liv + [affiche.replace(".", ",")]:
            if k not in local:
                raise ValueError(k)
        for k in [n, m]:
            if f"{k:,}".replace(",", " ") not in " ".join(
                " ".join(texte[page - 2 : page]).split()
            ):
                raise ValueError(k)
        a, b = [
            sum(D(k.replace(" ", "").replace(",", ".")) for k in g) for g in (prod, liv)
        ]
        yield dict(
            site=site,
            annee=2023,
            produits=n,
            livres=m,
            production=a,
            livraison=b,
            somme=a + b,
            calcul=round(a / n + b / m, 6),
            affiche=affiche,
            ecart_eur=round(a / n + b / m - D(affiche), 6),
            source=url + "#page=" + str(page),
            sha256=h,
        )


if __name__ == "__main__":
    ecrire("repas27.csv", list(couts(Path(sys.argv[1]))))
