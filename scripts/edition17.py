"""Ajouter les fiches et le calcul du temps à un site qui contient déjà v4."""

import json, shutil, sys
from pathlib import Path
from scripts.echantillons import lire, DOSSIER


def produire(dest):
    if not (dest / "v4" / "avis.json").exists():
        raise FileNotFoundError("Reconstruire la version 4 avant de servir les fiches")
    ids = lire("identites17.csv")
    registre = {r["siren"]: r["denomination"] for r in lire("registre17.csv")}
    sites = {r["siret"]: r["etat"] for r in lire("etablissements17.csv")}
    for r in ids:
        if r["siren"]:
            r["denomination"] = registre[r["siren"]]
            r["etat"] = sites.get(r["siret"], "")
    (dest / "annexe17.json").write_text(
        json.dumps(
            dict(ids=ids, links=lire("retours17.csv")),
            ensure_ascii=False,
            separators=(",", ":"),
        )
    )
    for a, b in [("couts17.html", "couts.html"), ("fiches17.html", "fiches17.html")]:
        shutil.copyfile(DOSSIER / a, dest / b)
    for nom in ["index.html", "lots16.html"]:
        p = dest / nom
        if p.exists() and 'href="fiches17.html"' not in p.read_text():
            p.write_text(
                p.read_text().replace(
                    "</b>", '</b><a href="fiches17.html">Historiques</a>', 1
                )
            )


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
