"""Contrôle d'une autre unité d'observation, sans imputation aux bornes."""

import csv, hashlib, sys
from collections import Counter
from decimal import Decimal
from pathlib import Path
from datetime import datetime
from scripts.echantillons import ecrire

URL = "https://static.data.gouv.fr/resources/sessions-de-charges-advenir-et-ademe-departements/20261201-230101/sessions-pdc-subventionnes-2026-11-prod.csv"
SHA = "2026e0828043ed9cd2e9286aa567f617683a5e8746be63c3c262d78a7075134c"


def sessions(p):
    with p.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("édition")
    t = {}
    vus = set()
    with p.open(encoding="utf-8-sig", newline="") as f:
        for x in csv.DictReader(f):
            g = x["id_domaine_subvention"]
            if g != "en_opu" or x["insee_code_region"] != "11":
                continue
            k = x["insee_code_departement"]
            c = t.setdefault(k, Counter())
            c["lignes"] += 1
            if not x["debut_session_timestamp"].startswith("2026-11"):
                continue
            c["novembre"] += 1
            sig = tuple(x.values())
            if sig in vus:
                continue
            vus.add(sig)
            c["distinctes"] += 1
            if not all(
                x[y]
                for y in (
                    "debut_session_timestamp",
                    "fin_session_timestamp",
                    "energie_delivree_Wh",
                )
            ):
                continue
            if datetime.fromisoformat(
                x["fin_session_timestamp"]
            ) <= datetime.fromisoformat(x["debut_session_timestamp"]):
                continue
            e = Decimal(x["energie_delivree_Wh"])
            if not e.is_finite() or e < 0:
                continue
            c["valides"] += 1
            if e > 0:
                c["positif"] += 1
            if x["succes_session"] == "True":
                c["succes"] += 1
            if (e > 0) != (x["succes_session"] == "True"):
                c["ecart"] += 1
    for dep, c in sorted(t.items()):
        yield dict(
            departement=dep,
            **{
                k: c[k]
                for k in (
                    "lignes",
                    "novembre",
                    "distinctes",
                    "valides",
                    "positif",
                    "succes",
                    "ecart",
                )
            },
            source=URL,
            sha256=SHA,
        )


if __name__ == "__main__":
    ecrire("energie33.csv", list(sessions(Path(sys.argv[1]))))
