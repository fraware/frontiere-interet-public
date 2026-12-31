"""Comparer deux éditions validées de la veille. Aucun envoi externe."""

import argparse, csv, json
from pathlib import Path
from scripts.diffusion import veille
from scripts.echantillons import lire


def differences(avant, apres, profil):
    _, a = veille(avant, profil)
    flux, b = veille(apres, profil, a)
    x, y = a["avis"], b["avis"]
    return flux, dict(
        ajouts=sorted(y.keys() - x.keys()),
        revisions=sorted(k for k in x.keys() & y.keys() if x[k] != y[k]),
        sorties=b["sorties_de_selection"],
        etat=b,
    )


def initialiser(apres, profil):
    """Enregistrer la référence sans attribuer de nouveautés à une période inconnue."""
    if not apres:
        raise ValueError("Édition initiale vide")
    _, etat = veille(apres, profil)
    flux, _ = veille(apres, profil, etat)
    return flux, dict(
        edition_initiale=True, ajouts=None, revisions=None, sorties=None, etat=etat
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--initialiser", action="store_true")
    p.add_argument("avant", type=Path, nargs="?")
    p.add_argument("profil", type=Path)
    p.add_argument("destination", type=Path)
    a = p.parse_args()
    if a.initialiser != (a.avant is None):
        p.error("Fournir soit --initialiser, soit le fichier précédent")
    apres = lire("avis_annuels.csv")
    profil = json.loads(a.profil.read_bytes())
    if a.initialiser:
        flux, b = initialiser(apres, profil)
    else:
        with a.avant.open(encoding="utf-8-sig") as f:
            avant = list(csv.DictReader(f, delimiter=";"))
        if not avant:
            raise ValueError("Édition antérieure vide")
        flux, b = differences(avant, apres, profil)
    a.destination.mkdir(parents=True, exist_ok=False)
    (a.destination / "veille.xml").write_bytes(flux)
    (a.destination / "changements.json").write_text(
        json.dumps(b, ensure_ascii=False, indent=2)
    )
