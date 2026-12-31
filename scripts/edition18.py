"""Ajouter la comparaison après l’édition 17."""

from scripts.edition17 import DOSSIER, Path, shutil, sys


def produire(dest):
    for nom in ["comparaison18.html", "annexe18.json"]:
        shutil.copyfile(DOSSIER / nom, dest / nom)
    for nom in ["index.html", "fiches17.html", "couts.html", "lots16.html"]:
        p = dest / nom
        if 'href="comparaison18.html"' not in p.read_text():
            p.write_text(
                p.read_text().replace(
                    "</nav>", '<a href="comparaison18.html">Comparer</a></nav>', 1
                )
            )


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
