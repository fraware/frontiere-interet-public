"""Étendre la sélection du SEAO aux clôtures sans révision repérée dans les fichiers contrôlés."""

from scripts.finances21 import contrats, lire, ecrire
from pathlib import Path
import subprocess, sys


def produire(p):
    p.mkdir(parents=True, exist_ok=True)
    for r in lire("quebec21.csv"):
        f = p / r["fichier"]
        if not f.exists():
            subprocess.run(
                ["curl", "-fsSL", "--retry", "2", r["url"], "-o", str(f)], check=True
            )
    t = list(contrats(p / "avril.zip", inclure_sous_dossiers=True))
    return [
        dict(
            **x,
            variation=(
                "stable"
                if not x["ecart_cad"]
                else "hausse" if x["ecart_cad"] > 0 else "baisse"
            ),
            contentieux="non renseigné",
        )
        for x in t
    ]


if __name__ == "__main__":
    ecrire("clotures23.csv", produire(Path(sys.argv[1])))
