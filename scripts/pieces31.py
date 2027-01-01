"""Contrôler les PDF municipaux et les références transcrites sur les images."""

from pathlib import Path
import hashlib, sys, subprocess, re
from scripts.echantillons import ecrire

BASE = "https://www.bourgenbresse.fr/cms_viewFile.php?idtf="
FICHIERS = [
    (
        "cr31-6667",
        29,
        "20-146861",
        "21/011",
        "2021-02-10",
        "SONEPAR SUD-EST",
        20000,
        100000,
        "annuel",
        BASE
        + "6667&path=Compte-rendu-succinct-du-Conseil-Municipal-du-lundi-29-mars-2021.pdf",
    ),
    (
        "cr31-19721",
        48,
        "22-143259",
        "22/161",
        "2022-12-30",
        "SONEPAR",
        20000,
        70000,
        "annuel",
        BASE
        + "19721&path=Compte-rendu-integral-du-Conseil-Municipal-du-6-Fevrier-2023.pdf",
    ),
    (
        "bc31off",
        51,
        "25-141387",
        "25/165",
        "2026-03-04",
        "SONEPAR France DISTRIBUTION",
        40000,
        200000,
        "accord entier",
        BASE
        + "42929&path=Compte-rendu-integral-du-Conseil-Municipal-du-lundi-13-Avril-2026.pdf",
    ),
]
ACTES = [
    (
        "cp31",
        "Cournonterral",
        "D2026-01",
        "https://ville-cournonterral.fr/documents/conseils-municipaux-22/2026-01-21_Conseil%20municipal/2026-01-21_D2026-01%20AP%20CP%20Groupe%20scolaire%20-%20Modification%20n3.pdf",
    ),
    (
        "per31",
        "Pernes-les-Fontaines",
        "DM2023-10",
        "https://www.perneslesfontaines.fr/uploads/media/Arr%C3%AAt%C3%A9s/publications_dgs/D%C3%A9cisions%20municipales/DM2023-10.pdf",
    ),
]


def pdf(d, f, url):
    p = d / (f + ".pdf")
    if not p.exists():
        subprocess.run(
            ["curl", "-fsSL", "--max-time", "90", url, "-o", str(p)], check=True
        )
    b = p.read_bytes()
    if not b.startswith(b"%PDF"):
        raise ValueError(f)
    return p, hashlib.sha256(b).hexdigest()


def actes(d):
    for f, ville, ref, url in ACTES:
        _, sha = pdf(d, f, url)
        yield dict(
            commune=ville,
            acte=ref,
            page="2" if f == "cp31" else "3-4",
            objet="opération 15021" if f == "cp31" else "lot 04 Juiverie",
            reglement_individualise="non démontré",
            sha256=sha,
            source=url,
        )


def attributions(d):
    for f, page, avis, ref, jour, nom, minimum, maximum, base, url in FICHIERS:
        p, sha = pdf(d, f, url)
        b = subprocess.check_output(
            [
                "pdftoppm",
                "-scale-to",
                "1420",
                "-f",
                str(page),
                "-l",
                str(page),
                "-singlefile",
                "-gray",
                str(p),
            ]
        )
        texte = subprocess.check_output(
            ["tesseract", "stdin", "stdout", "--psm", "6"], input=b
        ).decode()
        bloc = re.search(r"fourniture de lampes.{1,460}", texte, re.I | re.S)
        if not bloc or not all(
            k in bloc[0].lower().replace(" ", "")
            for k in (
                nom.lower().replace(" ", ""),
                ref,
                str(minimum),
                str(maximum),
                "/".join(reversed(jour.split("-"))),
            )
        ):
            raise ValueError((ref, bloc and bloc[0][:270]))
        yield dict(
            avis_candidat=avis,
            reference=ref,
            notification=jour,
            titulaire=nom,
            minimum_ht=minimum,
            maximum_ht=maximum,
            perimetre=base,
            identite_juridique="non démontrée par la page",
            page_pdf=page,
            sha256=sha,
            source=url,
        )


if __name__ == "__main__":
    d = Path(sys.argv[1])
    d.mkdir(exist_ok=True, parents=True)
    ecrire("actes31.csv", list(actes(d)))
    ecrire("attributions31.csv", list(attributions(d)))
