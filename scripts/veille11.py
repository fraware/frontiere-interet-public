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


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ["avant", "profil", "destination"]:
        p.add_argument(name, type=Path)
    a = p.parse_args()
    with a.avant.open(encoding="utf-8-sig") as f:
        avant = list(csv.DictReader(f, delimiter=";"))
    if not avant:
        raise ValueError("Édition antérieure vide")
    flux, b = differences(
        avant, lire("avis_annuels.csv"), json.loads(a.profil.read_bytes())
    )
    a.destination.mkdir(parents=True, exist_ok=False)
    (a.destination / "veille.xml").write_bytes(flux)
    (a.destination / "changements.json").write_text(
        json.dumps(b, ensure_ascii=False, indent=2)
    )
