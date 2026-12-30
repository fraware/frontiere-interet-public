"""Ajouter la note sur la valeur de l'information à l'édition précédente."""

from scripts.echantillons import DOSSIER
import shutil, sys
from pathlib import Path


def produire(dest):
    for nom in ("arbitrage24.html", "information24.js", "hybride22.js", "preuves23.js"):
        shutil.copyfile(DOSSIER / nom, dest / nom)
    for nom in ("index.html", "comparaison21.html"):
        p = dest / nom
        p.write_text(p.read_text().replace("arbitrage23.html", "arbitrage24.html"))


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
