"""Installer le dossier décisionnel sur le site doté des données v4 et de l’annexe 18."""

from scripts.echantillons import DOSSIER
import shutil, sys, json
from scripts.echantillons import lire
from pathlib import Path


def produire(dest):
    (dest / "temps19.json").write_text(
        json.dumps(lire("temps19.csv"), ensure_ascii=False)
    )
    for nom in ("comparaison21.html", "decision20.js", "publics21.js"):
        shutil.copyfile(DOSSIER / nom, dest / nom)
    for nom in ("index.html", "fiches17.html", "couts.html", "lots16.html"):
        p = dest / nom
        p.write_text(p.read_text().replace("comparaison20.html", "comparaison21.html"))


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
