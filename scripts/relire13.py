"""Relecture des rangs directement dans les éditions DECP originales."""

from scripts.longitudinal import fichier
from scripts.echantillons import lire
from scripts.paires13 import conditions
from scripts.suivi_sepia import normaliser
from pathlib import Path
from decimal import Decimal
import sys


def verifier(base):
    idx = {(r["mois"], int(r["rang"])): r for r in lire("etats13.csv")}
    paires = {s: a for a in lire("strictes.csv") for s in a["sources"].split()}
    for m, i, r in fichier(base):
        ref = f"{m}/{i}"
        if (
            "C25117" in str(r.get("id")).upper()
            or "service de recharge ouvert au public" in (r.get("objet") or "").lower()
        ):
            print(
                m, i, r.get("id"), r.get("objet", "")[:85], r.get("montant"), flush=True
            )
        if (m, i) not in idx and ref not in paires:
            continue
        tit = sorted({str(x["titulaire"]["id"]) for x in r.get("titulaires") or []})
        for a in (idx.pop((m, i), None), paires.pop(ref, None)):
            if not a:
                continue
            if (
                r["id"],
                r["acheteur"]["id"],
                normaliser(r["objet"]),
                Decimal(str(r["montant"])),
                tit,
                r["dateNotification"],
            ) != (
                a["marche"],
                a.get("siret", a.get("acheteur")),
                normaliser(a["objet"]),
                Decimal(a["montant"]),
                a["titulaires"].split(),
                a["notification"],
            ):
                raise ValueError(ref)
            if "paire" in a and conditions(r) != tuple(
                a[k] for k in ("forme", "technique", "prix", "execution")
            ):
                raise ValueError(ref)
            if "modifications" in a and len(r.get("modifications") or []) != int(
                a["modifications"]
            ):
                raise ValueError(ref)
    if idx or paires:
        raise ValueError("Rangs absents")
    print("Rangs conformes")


if __name__ == "__main__":
    verifier(Path(sys.argv[1]))
