"""Relecture des verrous npm et de la composition du sous-ensemble observable."""

import hashlib, base64, json, tarfile, sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from scripts.echantillons import DOSSIER, ecrire, lire
from scripts.mesures28 import developper
from scripts.irve23 import parc
from scripts.indicateurs29 import bilan

D = DOSSIER / "observations30"


def selection(t, ids):
    groupes = Counter(i[:5] for i in ids)
    fixe = Counter()
    for x in lire("parcs22.csv"):
        fixe[x["reseau"]] += int(x["n"])
    if groupes != fixe:
        raise ValueError("réseaux")
    for a, b in zip(t, t[1:]):
        if (
            datetime.fromisoformat(b["fin"]) - datetime.fromisoformat(a["fin"])
        ).total_seconds() > 7200:
            continue
        for age in (30, 60, 120):
            tous = bilan(a, b, age)
            lignes = []
            for g, n in sorted(groupes.items()):

                def sous(x):
                    return dict(
                        x,
                        points=[
                            p
                            for i, p in zip(ids, x["points"], strict=True)
                            if i.startswith(g)
                        ],
                    )

                r = bilan(sous(a), sous(b), age)
                lignes.append(r | dict(reseau=g))
            M = tous["eligibles"]
            if sum(x["eligibles"] for x in lignes) != M:
                raise ValueError("partition")
            # La distance de variation totale ne suppose aucune valeur pour les absents.
            dtv = (
                sum(abs(r["eligibles"] / M - r["parc"] / len(ids)) for r in lignes) / 2
                if M
                else None
            )
            for r in lignes:
                yield r | dict(
                    part_parc=round(r["parc"] / len(ids), 7),
                    part_eligible=round(r["eligibles"] / M, 7) if M else "",
                    distance=round(dtv, 7) if M else "",
                    reseaux_absents=sum(x["eligibles"] == 0 for x in lignes),
                )


def lectures():
    return [
        x
        for origine in [DOSSIER / "observations29", D]
        for p in sorted(origine.glob("irve*.json"))
        for x in developper(json.loads(p.read_bytes()))
    ]


def verrous(dossier):
    paquets = {}
    for x in lire("reprise19.csv"):
        k = x["id"]
        p = dossier / (k + "30.tgz")
        with p.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != x["sha256"]:
                raise ValueError(k)
        with tarfile.open(p) as t:
            (f,) = [
                m
                for m in t
                if m.name.count("/") == 1 and m.name.endswith("/package-lock.json")
            ]
            paquets[k] = json.load(t.extractfile(f))["packages"]
    return paquets


def inventaire(paquets, mesures):
    empreintes = {
        k: {v.get("integrity") for v in x.values()} for k, x in paquets.items()
    }
    for serie in mesures.values():
        a = serie[0]
        k = a["application"]
        cible = "sha512-" + base64.b64encode(bytes.fromhex(a["objet"])).decode()
        if cible not in empreintes[k] & empreintes[a["donneur"]]:
            raise ValueError(k)
        for chemin, val in paquets[k].items():
            if not chemin:
                continue
            i = val.get("integrity")
            autres = sorted(
                j for j in empreintes if j != k and i and i in empreintes[j]
            )
            yield dict(
                application=k,
                chemin=chemin,
                version=val.get("version", ""),
                integrite=i or "",
                autres=" ".join(autres),
                retrait_teste=int(i == cible),
            )


if __name__ == "__main__":
    ecrire(
        "selection30.csv", list(selection(lectures(), parc(DOSSIER / "etats22.csv")))
    )
    ecrire(
        "verrous30.csv",
        list(
            inventaire(
                verrous(Path(sys.argv[1])),
                json.loads((D / "composants.json").read_text()),
            )
        ),
    )
