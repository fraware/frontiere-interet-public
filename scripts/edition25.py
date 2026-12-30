"""Ajouter le classement des études à une copie du site du cycle 24."""

from scripts.echantillons import DOSSIER
import shutil, sys
from pathlib import Path


def produire(dest):
    for nom in (
        "arbitrage25.html",
        "information24.js",
        "etudes25.js",
        "hybride22.js",
        "preuves23.js",
    ):
        shutil.copyfile(DOSSIER / nom, dest / nom)
    for nom in ("index.html", "comparaison21.html"):
        p = dest / nom
        p.write_text(p.read_text().replace("arbitrage24.html", "arbitrage25.html"))


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
