"""Recherche bornée de références explicites et sensibilité du coût des denrées."""

from scripts.pieces25 import engagements
from scripts.echantillons import lire, ecrire
from decimal import Decimal as D
from pathlib import Path
import subprocess, hashlib, sys, re

URL = [
    "https://www.sqi.gouv.qc.ca/fileadmin/a_propos/publications/rapports_annuels/sqi_rapport-annuel-2023-2024_acc.pdf",
    "https://congresmtl.com/pdf/Rapport-annuel-2023-2024.pdf",
    "https://cdn-contenu.quebec.ca/cdn-contenu/adm/min/immigration/publications-adm/rapport-annuel-gestion/RA_annuel_gestion_2023-2024_MIFI.pdf",
    None,
    "https://cdn-contenu.quebec.ca/cdn-contenu/adm/min/emploi-solidarite-sociale/acces-information/Documents-transmis/0526/AI_M20263631_Contrat_TI_2020-2025.pdf",
    "https://draaf.bourgogne-franche-comte.agriculture.gouv.fr/cout-du-gaspillage-en-restauration-collective-a3588.html",
]


def charger(p):
    for i, url in enumerate(URL):
        if not url:
            continue
        f = p / f"doc26_{i}"
        if not f.exists():
            subprocess.run(
                ["curl", "-fsSL", "--max-time", "90", url, "-o", str(f)], check=True
            )
        b = f.read_bytes()
        if i == 5:
            if b"0,45 &euro;/repas" not in b:
                raise ValueError(url)
        elif not b.startswith(b"%PDF"):
            raise ValueError(url)
        yield dict(numero=i, url=url, sha256=hashlib.sha256(b).hexdigest())


def controle(p):
    docs = {
        i: subprocess.check_output(["pdftotext", "-layout", str(p / f"doc26_{i}"), "-"])
        .decode()
        .split("\f")
        for i in [0, 1, 2, 4]
    }
    actes = {x["seao"]: x for x in lire("clotures23.csv")}
    mentions = list(engagements(p))
    for x in lire("soldes24.csv"):
        r = x["reference"].strip()
        a = actes[x["seao"]]
        if (
            r != a["reference"].strip()
            or D(x["final"]) != D(a["final_cad"])
            or D(x["initial"]) + D(x["addition"]) != D(x["final"])
        ):
            raise ValueError(r)
        i = (
            0
            if a["organisme"].startswith("SQI-")
            else (
                1
                if r in ["CN209", "CN219"]
                else 2 if r.startswith("55307") else 4 if r == "700361609" else None
            )
        )
        pages = [
            str(j)
            for j, page in enumerate(docs.get(i, []), 1)
            if re.search(r"(?<!\w)" + re.escape(r) + r"(?!\w)", page, re.I)
        ]
        if i == 4 and not (
            pages == ["7"]
            and re.search(
                r"700361609.*ICO Technologies.*2024-04-27.*20 144 25", docs[4][6]
            )
        ):
            raise ValueError("ICO")
        yield dict(
            seao=x["seao"],
            reference=r,
            organisme=a["organisme"],
            titulaire=a["titulaire"],
            final_cad=x["final"],
            acte=x["acte"],
            document=i if i is not None else "",
            pages=" ".join(pages),
            annexes_mifi=sum(y["reference"] == r for y in mentions),
            preuve_reglement="",
        )


def sensibilite():
    for x in lire("charges24.csv"):
        achats = D(x["denrees_ttc_centimes"]) / 100
        for taux in (10, 25, 50):
            bornes = [
                min(achats, D(x[k]) * D(".45") * taux / 100)
                for k in ("repas_min", "repas_max")
            ]
            yield dict(
                site=x["site"],
                hypothese_pct=taux,
                achats_eur=achats,
                plafond_bas_eur=bornes[0],
                plafond_haut_eur=bornes[1],
                part_achats_min_pct=round(100 * bornes[0] / achats, 3),
                part_achats_max_pct=round(100 * bornes[1] / achats, 3),
                source=x["source"],
            )


if __name__ == "__main__":
    p = Path(sys.argv[1])
    ecrire("documents26.csv", list(charger(p)))
    ecrire("finances26.csv", list(controle(p)))
    ecrire("sensibilite26.csv", list(sensibilite()))
