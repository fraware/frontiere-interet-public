"""Recherche nominative dans les éditions DECP postérieures aux trois consultations."""

import json
import sys
import re
import csv
from hashlib import sha256
from pathlib import Path
from scripts.rapprocher_contrats import DOSSIER, MOIS
from scripts.suivi_sepia import normaliser

ACHETEURS = {
    "227200029": ("26-87420", r"26123|teleconsultation|medibus"),
    "834295354": (
        "26-66769 26-72066",
        r"2026tic000[89]|dossiers de candidature|tests de langue",
    ),
    "222400012": ("26-90724", r"2026smnb211|miallet"),
}


def candidats(rep):
    manifeste = json.loads((DOSSIER / "decp.json").read_text(encoding="utf-8"))
    for m in MOIS:
        if m < "2026-06":
            continue
        data = (rep / f"decp-{m}.json").read_bytes()
        if sha256(data).hexdigest() != manifeste[m]["extrait"]["sha256"]:
            raise ValueError(m)
        for i, r in enumerate(json.loads(data)["marches"]["marche"], 1):
            s = (r.get("acheteur") or {}).get("id", "")
            if s[:9] not in ACHETEURS:
                continue
            avis, motif = ACHETEURS[s[:9]]
            if re.search(motif, normaliser(f"{r.get('id')} {r.get('objet')}")):
                yield [
                    avis,
                    m,
                    i,
                    s,
                    r.get("id"),
                    r.get("objet"),
                    r.get("dateNotification"),
                    r.get("montant"),
                    " ".join(t["titulaire"]["id"] for t in r["titulaires"]),
                ]


if __name__ == "__main__":
    w = csv.writer(sys.stdout, delimiter=";", lineterminator="\n")
    w.writerow(
        "avis_candidats mois rang acheteur marché objet notification montant titulaires".split()
    )
    w.writerows(candidats(Path(sys.argv[1])))
