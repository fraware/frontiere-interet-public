"""Construire un site statique et son interface de lecture par collection."""

from scripts.echantillons import DOSSIER, lire
from scripts.diffusion import publier
from scripts.explorer import assembler
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import sys, json

TABLES = {
    "signaux": "Avis repérés",
    "recurrence": "Acheteurs récurrents",
    "repetition": "Procédures sur trois exercices",
    "appariements": "Marchés appariés",
    "apres365": "Devenir des 32 services",
    "horizons": "Suivi des 50 expérimentations",
    "reprises": "Adresses de code",
    "volumes": "Volumes mensuels",
    "avis_annuels": "Avis instruits du dernier exercice",
    "cohorte": "Fiches des expérimentations",
    "trajectoires": "Déclarations successives",
}


def edition(dest):
    api = dest / "v1"
    api.mkdir(parents=True, exist_ok=True)
    index = {}
    for k, t in TABLES.items():
        rr = (
            [r for y in (2025, 2024, 2023) for r in reversed(lire(f"signaux{y}.csv"))]
            if k == "signaux"
            else lire(k + ".csv")
        )
        data = json.dumps(rr, ensure_ascii=False, separators=(",", ":")).encode()
        (api / (k + ".json")).write_bytes(data)
        index[k] = dict(
            titre=t,
            fichier=k + ".json",
            lignes=len(rr),
            champs=list(rr[0]),
            sha256=sha256(data).hexdigest(),
        )
    (api / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2))
    with TemporaryDirectory() as tmp:
        p = Path(tmp) / "sortie"
        publier(p)
        assembler(p)
        for f in p.glob("*.html"):
            (
                dest / ("repertoire.html" if f.name == "index.html" else f.name)
            ).write_text(
                f.read_text()
                .replace(
                    "Frontière · 28 décembre 2026",
                    '<a href="index.html">Observatoire</a> · 28 décembre 2026',
                )
                .replace(">Répertoire</a>", ">Observatoire</a>")
            )
    (dest / "index.html").write_bytes((DOSSIER / "portail.html").read_bytes())


if __name__ == "__main__":
    edition(Path(sys.argv[1]).resolve())
