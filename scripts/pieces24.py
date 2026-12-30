"""Contrôle des sources de financement et des entrées observées de techniciens SIC."""

from scripts.echantillons import lire, ecrire
import hashlib, sys, subprocess
from pathlib import Path
from decimal import Decimal

SOURCES = [
    "https://cdn-contenu.quebec.ca/cdn-contenu/adm/min/transports/ministere-des-transports/acces-information/contrats-engagements/engagements_financiers/2024-2025/Engagements-financiers-04-2024.pdf",
    "https://cdn-contenu.quebec.ca/cdn-contenu/adm/min/emploi-solidarite-sociale/acces-information/Documents-transmis/0526/AI_M20263631_Contrat_TI_2020-2025.pdf",
    "https://download.doubs.fr/mohican/deliberations/D%C3%A9lib%C3%A9ration-5337-309_Annexe.pdf",
    "https://letrois.info/economie-social/belfort-les-travaux-de-la-cantine-du-college-vauban-sont-termines/",
] + [
    "https://www.interieur.gouv.fr/sites/minint/files/medias/documents/2026-02/rsu_2023.pdf"
]
HASH = [
    "0ff2c01ae510c4cd4e526a1bc4bcf1e4631faa3290811d3b549a7e8d4c1bf6f5",
    "2214889d8005d809f703f691a5245ecf20aadd06d6b9439d24906cbb9745bb40",
    "7451ad0beb6c46f44419d876973da6ddd023234d7f09dbda003ac59a865954ba",
    "fe1dfffcb5c9e4aa60e626112f5525e50858335c9cdd815d0e873a813de3f072",
    "206aa25c068495d9ab73b4fd95da90ba329c4c719aa0545301d4bfb7e6eda178",
]


def controler(p):
    p.mkdir(parents=True, exist_ok=True)
    pages = []
    for i, url in enumerate(SOURCES):
        f = p / ("piece" + str(i) if i < 4 else "rsu.pdf")
        if not f.exists():
            subprocess.run(
                ["curl", "-fsSL", "--max-time", "120", url, "-o", str(f)], check=True
            )
        if hashlib.sha256(f.read_bytes()).hexdigest() != HASH[i]:
            raise ValueError(url)
        s = (
            f.read_text()
            if i == 3
            else subprocess.check_output(["pdftotext", "-layout", str(f), "-"]).decode()
        )
        pages.append([""] + [" ".join(x.split()) for x in s.split("\f")])
    for i, n, clues in [
        (0, 19, ["9001-24-NB03", "59 485,00"]),
        (0, 47, ["9001-24-NB03", "9 483,86", "68 968,86", "2024-04-19"]),
        (1, 7, ["700361609", "20 144 25", "2024-04-27"]),
        (2, 81, ["Jules HAAG", "6,8 M€ HT", "RESTAURATION"]),
        (3, 1, ["Vauban", "1,6 million", "400 000 euros"]),
        (4, 48, ["Technicien SIC 15 157 172"]),
        (4, 51, ["Technicien SIC", "Recrutement par concours 15 15"]),
        (4, 54, ["Technicien SIC", "Recrutement par concours 3 26 29"]),
        (4, 57, ["Technicien SIC", "Total filière SIC"]),
    ]:
        if not all(x in pages[i][n] for x in clues):
            raise ValueError((i, n, clues))
        yield dict(
            source=SOURCES[i],
            page=n if i != 3 else "",
            sha256=HASH[i],
            controle=" | ".join(clues),
        )


def recrutements():
    # Lecture des tableaux du rapport social unique 2023, totaux reconstitués par voie.
    for service, page, mut, dispo, det, integ, rein, concours, autres in [
        ("Secrétariat général", 51, 26, 1, 28, 2, 8, 15, 2),
        ("Police nationale", 54, 12, 0, 36, 0, 7, 29, 3),
        ("Gendarmerie nationale", 57, 2, 0, 1, 0, 0, 0, 0),
    ]:
        yield dict(
            annee=2023,
            perimetre=service,
            mutations=mut,
            mises_a_disposition=dispo,
            detachements=det,
            integrations=integ,
            reintegrations=rein,
            concours=concours,
            autres=autres,
            total=sum([mut, dispo, det, integ, rein, concours, autres]),
            session="",
            desistements="",
            vacances_persistantes="",
            source=SOURCES[4] + f"#page={page}",
        )


def depenses():
    for x in lire("charges21.csv"):
        nom = x["etablissement"]
        n, m = int(x["repas_tableau2"]), int(x["repas_annexe6"])
        r = dict(
            site=nom,
            etp=x["etp_restauration"],
            denrees_ttc_centimes=x["denrees_ttc_centimes"],
            repas_min=min(n, m),
            repas_max=max(n, m),
            personnel_execute_eur="",
            energie_executee_eur="",
            investissement_execute_eur="",
            operation_annoncee_eur="",
            aide_annoncee_eur="",
            qualification="",
            source=x["source"],
            source_operation="",
        )
        if "Vauban" in nom:
            r.update(
                operation_annoncee_eur=1600000,
                aide_annoncee_eur=400000,
                qualification="Cantine, 2020, presse locale, régime fiscal non précisé",
                source_operation=SOURCES[3],
            )
        if "Haag" in nom:
            r.update(
                operation_annoncee_eur=6800000,
                qualification="Restauration, programme 2021, hors taxes, rapprochement avec le montant de 9 M€ non établi",
                source_operation=SOURCES[2] + "#page=81",
            )
        if not Decimal(x["etp_restauration"]) > 0:
            raise ValueError(nom)
        yield r


if __name__ == "__main__":
    ecrire("pieces24.csv", list(controler(Path(sys.argv[1]))))
    ecrire("entrees24.csv", list(recrutements()))
    ecrire("charges24.csv", list(depenses()))
