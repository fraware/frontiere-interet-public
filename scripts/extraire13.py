"""Contrôler les éditions sources et préparer deux extraits locaux privés."""

from scripts.longitudinal import fichier, DOSSIERS
from scripts.echantillons import lire
from scripts.paires11 import FONCTIONS, normaliser
from pathlib import Path
import json, re, sys


def produire(base, sortie):
    sortie.mkdir(exist_ok=False)
    cles = {(r["acheteur"], r["marche"]) for r in lire("candidats_decp.csv")} | DOSSIERS
    acheteurs = {s for s, _ in cles}
    regles = [[re.compile(x) for x in expr] for expr in FONCTIONS.values()]
    with (sortie / "pistes").open("w") as f, (sortie / "selection").open("w") as g:
        for m, i, r in fichier(base):
            s = (r.get("acheteur") or {}).get("id")
            if s in acheteurs:
                print(json.dumps([m, i, r]), file=f)
            if m.startswith("2025-") and r.get("id") and s:
                o = normaliser(r.get("objet") or "")
                eligible = str(r.get("dateNotification")).startswith("2025-") and any(
                    all(x.search(o) for x in expr) for expr in regles
                )
                print(
                    json.dumps(
                        [
                            m,
                            i,
                            (
                                r
                                if eligible
                                else {"acheteur": r["acheteur"], "id": r["id"]}
                            ),
                        ]
                    ),
                    file=g,
                )


if __name__ == "__main__":
    produire(*map(Path, sys.argv[1:]))
