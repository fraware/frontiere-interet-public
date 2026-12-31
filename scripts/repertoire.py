"""Répertoire de pistes institutionnelles reliées aux observations du corpus."""

import csv
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "capacites"
CHOIX = {
    "FAC05": "exploitation constatée",
    "PAY04": "délai déclaré",
    "FON04": "exploitation déclarée",
    "OCS02": "production déclarée",
    "INE01": "évaluation publiée",
    "ESP02": "usage déclaré",
    "ARO01": "démonstrateur",
    "MAN03": "formation déclarée",
    "MUS01": "activité reprise",
    "CAL02": "équipement renouvelé",
    "RAD03": "substitution documentée",
    "AVI03": "conformité rapportée",
}


def index(nom):
    rows = {}
    for d in (BASE, BASE / "panel"):
        with (d / (nom + ".csv")).open(encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter=";"):
                if r["id"] in rows:
                    raise ValueError(r["id"])
                rows[r["id"]] = r
    return rows


def lignes():
    observations, taches, sources = map(index, ("observations", "taches", "sources"))
    for identifiant, preuve in CHOIX.items():
        o = observations[identifiant]
        t = taches[identifiant[:3]]
        s = sources[o["source"]]
        yield dict(
            id=identifiant,
            organisme=t["unite"],
            mission_du_corpus=t["nom"],
            preuve=preuve,
            periode=o["date"],
            date_de=o["horloge"],
            realisation=o["fait"],
            source=s["url"],
            passage=o["repere"],
            limite=t["limite"],
            epreuve=t["epreuve"],
            disponibilite="inconnue",
        )


def produire(f):
    rows = list(lignes())
    w = csv.DictWriter(f, fieldnames=rows[0].keys(), delimiter=";", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)


if __name__ == "__main__":
    import sys

    produire(sys.stdout)
