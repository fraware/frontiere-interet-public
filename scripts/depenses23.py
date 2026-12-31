"""Chercher les dépenses additionnelles publiées pour les contrats rapprochés du SEAO."""

import sys, zipfile, hashlib
import xml.etree.ElementTree as ET
from pathlib import Path
from decimal import Decimal
from collections import defaultdict
from scripts.echantillons import lire, ecrire


def produire(p):
    lignes = defaultdict(list)
    for source in lire("quebec21.csv"):
        f = p / source["fichier"]
        if hashlib.sha256(f.read_bytes()).hexdigest() != source["sha256"]:
            raise ValueError(f)
        with zipfile.ZipFile(f) as z:
            (nom,) = [n for n in z.namelist() if Path(n).name.startswith("Depenses_")]
            for x in ET.fromstring(z.read(nom)):
                k = x.findtext("numeroseao"), x.findtext("numero")
                for d in x.findall("depenses/depense"):
                    lignes[k].append(
                        (
                            nom,
                            d.findtext("datedepense"),
                            Decimal(d.findtext("montantdepense")),
                        )
                    )
    for x in lire("clotures23.csv"):
        items = lignes[x["seao"], x["reference"]]
        somme = sum((r[2] for r in items), Decimal(0))
        chronologie = all(x["adjudication"] <= r[1] <= x["fin"] for r in items)
        yield dict(
            dans_periode=int(chronologie) if items else "",
            rapprochement=int(
                bool(items) and chronologie and somme == Decimal(x["ecart_cad"])
            ),
            seao=x["seao"],
            reference=x["reference"],
            meme_exercice_2024=int(x["adjudication"][:4] == x["fin"][:4] == "2024"),
            variation=x["variation"],
            lignes=len(items),
            sources=" | ".join(sorted(set(r[0] for r in items))),
            dates=" | ".join(sorted(r[1] for r in items)),
            total_cad=somme if items else "",
            residu_cad=Decimal(x["ecart_cad"]) - somme if items else "",
        )


if __name__ == "__main__":
    ecrire("depenses23.csv", list(produire(Path(sys.argv[1]))))
