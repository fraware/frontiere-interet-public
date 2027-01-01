"""Comparer QualiCharge au consolidé sur deux lectures et deux dimensions de contrôle."""

import csv, sys, hashlib
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict
from scripts.echantillons import DOSSIER, ecrire, lire
from scripts.irve23 import parc

IDF = {"75", "77", "78", "91", "92", "93", "94", "95"}
OPERATEUR = "Bouygues Energies & Services"
URL = "https://proxy.transport.data.gouv.fr/resource/"
FICHIERS = [
    ("sta31", "consolidation-transport-irve-statique"),
    ("qstatique", "qualicharge-irve-statique"),
    ("dyn31", "consolidation-nationale-irve-dynamique"),
    ("qdynamique", "qualicharge-irve-dynamique"),
    ("bnational", "consolidation-nationale-irve-dynamique"),
    ("bdynamique", "qualicharge-irve-dynamique"),
]


def lignes(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def charger(p, cles):
    d = {}
    for x in lignes(p):
        i = x["id_pdc_itinerance"]
        if i not in cles:
            continue
        if i in d:
            raise ValueError((p, i))
        h = datetime.fromisoformat(x["horodatage"])
        if h.tzinfo is None:
            raise ValueError(i)
        d[i] = (h, x["etat_pdc"], x["occupation_pdc"])
    return d


def produire(rep):
    ids = set(parc(DOSSIER / "etats22.csv"))
    stat = {
        r["id_pdc_itinerance"]: r
        for r in lignes(rep / "sta31")
        if r["id_pdc_itinerance"] in ids
    }
    if set(stat) != ids:
        raise ValueError("cohorte modifiée")
    info = {}
    for x in lignes(rep / "qstatique"):
        i = x["id_pdc_itinerance"]
        if i in info:
            raise ValueError(i)
        info[i] = (x["nom_operateur"], x["code_insee_commune"][:2])
    s = ids | {i for i, (op, _) in info.items() if op == OPERATEUR}
    n, q, n2, q2 = [
        charger(rep / f, s if f in ("dyn31", "bnational") else ids | info.keys())
        for f, _ in FICHIERS[2:]
    ]
    t = []
    for i in sorted(ids | {i for i, (op, _) in info.items() if op == OPERATEUR}):
        op, dep = info.get(i, ("", ""))

        def temps(d):
            return d[i][0].isoformat() if i in d else ""

        t.append(
            dict(
                point=i,
                cohorte=int(i in ids),
                departement=dep,
                operateur=op,
                source_statique=stat.get(i, {}).get("datagouv_dataset_id", ""),
                national=temps(n),
                origine=temps(q),
                national2=temps(n2),
                origine2=temps(q2),
                accord1=int(n[i] == q[i]) if i in n and i in q else "",
                accord2=int(n2[i] == q2[i]) if i in n2 and i in q2 else "",
                etat=n2[i][1] if i in n2 else "",
            )
        )
    ecrire("points31.csv", t)
    m = []
    for f, k in FICHIERS:
        with (rep / f).open("rb") as a:
            m.append(
                dict(
                    fichier=f,
                    sha256=hashlib.file_digest(a, "sha256").hexdigest(),
                    source=URL + k,
                )
            )
    ecrire("sources31.csv", m)
    # Contrôles sur tous les points statiques de la source, y compris les non-appariés.
    unite = defaultdict(list)
    for i, (op, dep) in info.items():
        geo = "inconnu" if not dep else "IDF" if dep in IDF else "hors IDF"
        unite[op == OPERATEUR, geo].append(i)
    for (meme, zone), u in sorted(unite.items()):
        h = [q2[i][0] for i in u if i in q2]
        yield dict(
            meme_operateur=int(meme),
            zone=zone,
            points=len(u),
            presents=len(h),
            apres_13h=sum(
                v >= datetime.fromisoformat("2026-12-31T13:00:00Z") for v in h
            ),
            recents=sum(
                datetime.fromisoformat("2027-01-01T09:41:10Z")
                <= v
                <= datetime.fromisoformat("2027-01-01T10:41:10Z")
                for v in h
            ),
        )


def bilan(t):
    fin = datetime.fromisoformat("2027-01-01T10:41:10Z")
    for k in sorted({a["point"][:5] for a in t}):
        u = [a for a in t if a["point"].startswith(k)]
        for m in (60, 360, 1440):
            frais = [
                x
                for x in u
                if x["national2"]
                and timedelta(0)
                <= fin - datetime.fromisoformat(x["national2"])
                <= timedelta(minutes=m)
            ]
            s = sum(x["etat"] == "en_service" for x in frais)
            h = sum(x["etat"] == "hors_service" for x in frais)
            yield dict(
                reseau=k,
                minutes=m,
                n=len(u),
                origine=sum(bool(x["origine2"]) for x in u),
                national=sum(bool(x["national2"]) for x in u),
                accords=sum(x["accord2"] == "1" for x in u),
                dernier=max(x["origine2"] for x in u),
                service=s,
                hors_service=h,
                bas=round(s / len(u), 6),
                haut=round(1 - h / len(u), 6),
            )


if __name__ == "__main__":
    ecrire("temoins31.csv", list(produire(Path(sys.argv[1]))))
    ecrire("bornes31.csv", list(bilan(lire("points31.csv"))))
