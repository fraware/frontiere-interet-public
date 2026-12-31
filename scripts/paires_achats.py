"""Reproduire le plan figé dans demande/PLAN_PAIRES.md avec les fichiers DECP."""

import csv
import json
import re
import sys
from collections import defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

from scripts.rapprocher_contrats import DOSSIER


def candidats(racine, *, avec_cle=False):
    meta = json.loads((DOSSIER / "decp.json").read_text(encoding="utf-8"))
    vus = set()
    for m in range(1, 13):
        mois = f"2025-{m:02}"
        data = (racine / f"decp-{mois}.json").read_bytes()
        if sha256(data).hexdigest() != meta[mois]["extrait"]["sha256"]:
            raise ValueError(mois)
        for i, r in enumerate(
            json.loads(data, parse_float=Decimal)["marches"]["marche"], 1
        ):
            cpv = str(r.get("codeCPV"))
            s = str((r.get("acheteur") or {}).get("id"))
            if not (
                re.fullmatch(
                    "(72|48|30)[0-9]{6}" + ("(-[0-9])?" if avec_cle else ""), cpv
                )
                and re.fullmatch("[0-9]{14}", s)
            ):
                continue
            if not (
                r.get("id")
                and str(r.get("dateNotification")).startswith("2025-")
                and (r.get("montant") or 0) >= 10000
                and (r.get("dureeMois") or 0) > 0
            ):
                continue
            cle = s[:9], r["id"]
            if cle in vus:
                continue
            vus.add(cle)
            if r.get("procedure") and r.get("nature"):
                yield (mois, i), dict(r, codeCPV=cpv[:8])


def apparier(rows):
    groupes = defaultdict(list)
    paires = []
    for pos, r in rows.items():
        groupe = groupes[
            tuple(r[k] for k in ("codeCPV", "procedure", "nature", "dureeMois"))
        ]
        jour = date.fromisoformat(r["dateNotification"])
        for autre, dt in groupe:
            ecart = abs((jour - dt).days)
            if ecart > 30:
                continue
            a, b = sorted([r["montant"], rows[autre]["montant"]])
            if b * 4 <= a * 5:
                paires.append((ecart, Fraction(b) / Fraction(a), autre, pos))
        groupe.append((pos, jour))
    vus, selection = set(), []
    for jours, _, a, b in sorted(paires):
        ids = {rows[p]["acheteur"]["id"][:9] for p in (a, b)}
        if len(ids) == 2 and ids.isdisjoint(vus):
            selection.append((a, b, jours))
            vus.update(ids)
            if len(selection) == 10:
                return selection
    raise ValueError("Nombre de paires insuffisant")


def produire(racine, sortie):
    rows = dict(candidats(racine))
    pairs = apparier(rows)
    writer = csv.writer(sortie, delimiter=";", lineterminator="\n")
    writer.writerow(
        "paire mois rang siret marché notification cpv procédure nature durée montant objet offres écart_jours écart_offres".split()
    )
    for i, (a, b, jours) in enumerate(pairs, 1):
        x, y = [rows[p].get("offresRecues") for p in (a, b)]
        delta = abs(x - y) if all(type(t) is int and t > 0 for t in (x, y)) else ""
        for pos in (a, b):
            r = rows[pos]
            writer.writerow(
                [
                    i,
                    *pos,
                    r["acheteur"]["id"],
                    r["id"],
                    r["dateNotification"],
                    r["codeCPV"],
                    r["procedure"],
                    r["nature"],
                    r["dureeMois"],
                    r["montant"],
                    " ".join((r.get("objet") or "").split()),
                    r.get("offresRecues"),
                    jours,
                    delta,
                ]
            )


if __name__ == "__main__":
    produire(Path(sys.argv[1]), sys.stdout)
