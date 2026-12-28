"""Maintenir les ressources v1 et publier séparément les collections v2."""

from scripts.edition11 import edition
from scripts.actualiser12 import actualiser, ecrire
from scripts.echantillons import lire, DOSSIER
from datetime import date
from pathlib import Path
import sys

TABLES = {
    "veille": "Veille depuis octobre 2026",
    "changements": "Modifications de la veille",
    "retours": "Acheteurs qui consultent à nouveau",
    "calendrier": "Dates de fin à vérifier",
    "notices": "Trois exercices du BOAMP",
    "ecarts": "Écarts par paire",
    "perimetres": "Conditions de prix et d’exécution",
    "transmissions": "Formation et transferts de compétences",
    "destinations": "Services après expérimentation",
    "restaurations": "Reprises de données",
}


def produire(dest, cache=None):
    edition(dest)
    api = dest / "v2"
    api.mkdir(exist_ok=True)
    idx = {}
    for k, t in TABLES.items():
        if k in ("veille", "changements"):
            continue
        rows = (
            [r for y in range(2023, 2026) for r in lire(f"notices{y}.csv")]
            if k == "notices"
            else lire(k + ".csv")
        )
        idx[k] = dict(
            titre=t,
            fichier=k + ".json",
            lignes=len(rows),
            champs=list(rows[0]),
            sha256=ecrire(api / (k + ".json"), rows),
        )
    if (api / "veille.json").exists():
        raise FileExistsError(
            "Construire dans un dossier neuf pour préserver la veille"
        )
    ecrire(api / "index.json", idx)
    actualiser(api, date(2026, 12, 27), cache)
    (dest / "index.html").write_bytes((DOSSIER / "portail12.html").read_bytes())


if __name__ == "__main__":
    produire(
        Path(sys.argv[1]).resolve(), Path(sys.argv[2]) if len(sys.argv) > 2 else None
    )
