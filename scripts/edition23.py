"""Installer le comparateur avec provenance en conservant la page précédente."""

from scripts.echantillons import DOSSIER
import shutil, sys
from pathlib import Path


def produire(dest):
    for nom in ("arbitrage23.html", "hybride22.js", "preuves23.js"):
        shutil.copyfile(DOSSIER / nom, dest / nom)
    for nom in ("index.html", "comparaison21.html"):
        p = dest / nom
        p.write_text(p.read_text().replace("hybride22.html", "arbitrage23.html"))


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
