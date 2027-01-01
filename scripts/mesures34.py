"""Contrôles des observations physiques et des sorties réseau."""

import csv, gzip, hashlib, json, sys
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from scripts.echantillons import DOSSIER, ecrire, lire
from scripts.sondes30 import vague
from scripts.campagne34 import GROUPES


def sessions(d):
    vus = set()
    for x in json.loads((d / "index.json").read_text()):
        p = d / x["nom"]
        b = p.read_bytes()
        if (
            hashlib.sha256(b).hexdigest() != x["sha256"]
            or hashlib.sha1(f"blob {len(b)}\0".encode() + b).hexdigest() != x["blob"]
            or p.name in vus
        ):
            raise ValueError(p)
        vus.add(p.name)
        with gzip.open(p, "rt") as f:
            rows = list(csv.reader(f))[1:]
        t = [datetime.fromisoformat(r[0]) for r in rows]
        if t != sorted(t) or not all(a.tzinfo for a in t):
            raise ValueError(p)
        e = [Decimal(r[5]) for r in rows]
        if any(not a.is_finite() or a < 0 for a in e):
            raise ValueError(p)
        actif = {a for a, r in zip(t, rows) if Decimal(r[1]) > 0}
        yield dict(
            point="-".join(p.name.split("-")[:4]),
            site=x["station"],
            session=p.name,
            debut=t[0].isoformat(),
            fin=t[-1].isoformat(),
            lignes=len(t),
            horodatages_repetes=len(t) - len(set(t)),
            instants_courant_positif=len(actif),
            reculs=sum(a > b for a, b in zip(e, e[1:])),
            pic_kwh=max(e),
            dernier_kwh=e[-1],
            preuve=int(len(actif) > 1 and max(e) > min(e)),
            sha256=x["sha256"],
            source=x["url"],
        )


def comparer(root):
    for cycle, noms in [
        (33, ["local", "distant"]),
        (34, ["local", "ubuntu22", "ubuntu24"]),
    ]:
        sorties = {}
        for nom in noms:
            p = root / f"observations{cycle}" / (nom + ".json")
            x = json.loads(p.read_bytes())
            a = x["avant"]["asn"]
            if not a or a != x["apres"]["asn"]:
                raise ValueError(p)
            sorties.setdefault(a, []).append((nom, x["mesure"]["parcours"]))
        if len(sorties) < 2:
            raise ValueError("sorties")
        for r in vague({nom: t for v in sorties.values() for nom, t in v}):
            yield dict(cycle=cycle, asn=",".join(sorted(sorties)), **r)


def bilan(p):
    with gzip.open(p) as f:
        t = json.load(f)
    for x in t:
        for g in GROUPES:
            a = [
                datetime.fromisoformat(v[0])
                for k, v in x["points"].items()
                if k.startswith(g)
            ]
            yield dict(
                flux=x["flux"],
                reseau=g,
                fin=x["fin"],
                points=len(a),
                dernier=max(a).isoformat(),
                sha256=x["sha256"],
            )


if __name__ == "__main__":
    d = Path(sys.argv[1])
    ecrire("sessions34.csv", list(sessions(d / "acn")))
    ecrire("postes34.csv", list(comparer(DOSSIER)))
    ecrire(
        "visibilite34.csv",
        list(bilan(d / "irve/paire.json.gz"))
        + list(bilan(d / "distant/paire.json.gz")),
    )
