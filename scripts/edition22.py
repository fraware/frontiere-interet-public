"""Ajouter le comparateur aux deux points d’entrée de l’édition 21."""

from scripts.echantillons import DOSSIER
from pathlib import Path
import shutil, sys


def produire(dest):
    for suffixe in ["html", "js"]:
        nom = "hybride22." + suffixe
        shutil.copyfile(DOSSIER / nom, dest / nom)
    for nom in ["index.html", "comparaison21.html"]:
        p = dest / nom
        s = p.read_text()
        if 'href="hybride22.html"' not in s:
            if "</nav>" not in s:
                raise ValueError(nom)
            p.write_text(
                s.replace(
                    "</nav>",
                    '<a href="hybride22.html">Trois organisations</a></nav>',
                    1,
                )
            )


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
