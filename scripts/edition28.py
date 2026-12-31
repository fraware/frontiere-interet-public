"""Ajouter la décision séquentielle sans modifier les pages archivées."""

from scripts.echantillons import DOSSIER
import shutil, sys
from pathlib import Path


def produire(dest):
    for nom in (
        "arbitrage28.html",
        "sequence27.js",
        "portefeuille26.js",
        "information24.js",
        "etudes25.js",
        "hybride22.js",
        "preuves23.js",
    ):
        shutil.copyfile(DOSSIER / nom, dest / nom)
    for nom in ("index.html", "comparaison21.html"):
        p = dest / nom
        s = p.read_text().replace("arbitrage27.html", "arbitrage28.html")
        if "arbitrage28.html" not in s:
            raise ValueError(nom)
        p.write_text(s)


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
