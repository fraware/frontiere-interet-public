"""Croisement du tableau 2 et de l'annexe 6 de la CRC Bourgogne-Franche-Comté."""

from scripts.echantillons import lire, ecrire
import sys, subprocess, hashlib
from pathlib import Path

# Lecture par établissement du tableau 2. Effectifs en dixièmes d'ETP.
TABLE = {
    "Grévy": (65000, 45),
    "Aragon": (99360, 42),
    "Vauban": (61220, 50),
    "Lumière": (105644, 120),
    "Janot-Curie": (165816, 100),
    "Haag": (261608, 220),
    "Montchapet": (115798, 40),
    "Bonaparte": (68082, 80),
    "Mancy": (53465, 40),
    "Rostand": (60479, 52),
    "Lallemand": (34538, 40),
}


def produire(p):
    t = lire("repas20.csv")
    if hashlib.sha256(p.read_bytes()).hexdigest() != t[0]["sha256"]:
        raise ValueError(p)
    pages = (
        subprocess.check_output(["pdftotext", "-layout", str(p), "-"])
        .decode()
        .split("\f")
    )
    page, texte = next(
        (i, s)
        for i, s in enumerate(pages, 1)
        if "Description des onze EPLE" in s and "261 608" in s
    )
    for r in t:
        (name,) = [k for k in TABLE if k in r["etablissement"]]
        n, e = TABLE[name]
        v = f"{n:,}".replace(",", " ")
        if not any(
            v in line
            and line.split()[-1] == str(e / 10).removesuffix(".0").replace(".", ",")
            for line in texte.splitlines()
        ):
            raise ValueError(name)
        yield dict(
            etablissement=r["etablissement"],
            repas_tableau2=n,
            repas_annexe6=r["repas"],
            etp_restauration=e / 10,
            denrees_ttc_centimes=r["achats_ttc_centimes"],
            hors_denrees_implicite_centimes=(
                r["hors_denrees_implicite_centimes"] if n == int(r["repas"]) else ""
            ),
            personnel_eur="",
            energie_eur="",
            amortissement_eur="",
            source=r["source"].split("#")[0] + "#page=" + str(page),
        )


if __name__ == "__main__":
    ecrire("charges21.csv", list(produire(Path(sys.argv[1]))))
