"""Contrôler la totalité de chaque édition avant de retenir des candidats par acheteur."""

import hashlib, json, subprocess, sys
from pathlib import Path

from scripts.echantillons import lire


def extraire(x, p):
    import ijson

    with p.open("rb") as f:
        if (
            p.stat().st_size != int(x["octets"])
            or hashlib.file_digest(f, "sha1").hexdigest() != x["sha1"]
        ):
            raise ValueError(p)
        f.seek(0)
        prefix = (
            "marches.item"
            if x["nom"] in ("decp-2019.json", "decp-2022.json")
            else "marches.marche.item"
        )
        for i, r in enumerate(ijson.items(f, prefix), 1):
            ident = str(r.get("acheteur.id") or (r.get("acheteur") or {}).get("id"))[:9]
            if ident in ("213400880", "218400885", "210100533", "218301182"):
                yield dict(edition=x["nom"], rang=i, siren=ident, ligne=r)
        if i != int(x["total"]):
            raise ValueError(i)


def reconstruire(d):
    from tempfile import TemporaryDirectory

    d.mkdir(exist_ok=True, parents=True)
    for x in sorted(lire("editions29.csv"), key=lambda a: a["nom"]):
        nom = x["nom"]
        with TemporaryDirectory(dir=d) as tmp:
            p = Path(tmp) / nom
            subprocess.run(
                [
                    "curl",
                    "-fsSL",
                    "--max-time",
                    "260",
                    "--retry",
                    "2",
                    x["lien"],
                    "-o",
                    str(p),
                ],
                check=True,
            )
            t = list(extraire(x, p))
            (d / (nom + ".lignes")).write_text(
                "".join(
                    json.dumps(a, default=str, ensure_ascii=False) + "\n" for a in t
                )
            )


def tableaux(d):
    from scripts.echantillons import ecrire
    from decimal import Decimal

    def cents(v):
        if v is None:
            return ""
        z = 100 * Decimal(v)
        if z != int(z):
            raise ValueError(v)
        return int(z)

    controle = []
    modifs = []
    sous = []
    bourg = []
    for f in sorted(lire("editions29.csv"), key=lambda a: a["nom"]):
        t = [
            json.loads(l) for l in (d / (f["nom"] + ".lignes")).read_text().splitlines()
        ]
        b = [r for r in t if r["siren"] == "210100533"]
        if len(b) != int(f["bourg"]) or any(r["edition"] != f["nom"] for r in t):
            raise ValueError(f["nom"])
        controle.append(
            dict(
                edition=f["nom"],
                quatre_acheteurs=len(t),
                bourg=len(b),
                bourg_2019=sum(
                    r["ligne"]["dateNotification"].startswith("2019") for r in b
                ),
            )
        )
        for r in b:
            a = r["ligne"]
            if (
                a["dateNotification"].startswith("2019")
                or "lampe" in a["objet"].lower()
            ):
                bourg.append(
                    dict(
                        edition=f["nom"],
                        rang=r["rang"],
                        reference=a["id"],
                        notification=a["dateNotification"],
                        objet=" ".join(a["objet"].split()),
                        centimes=cents(a.get("montant")),
                        mois=a.get("dureeMois"),
                        titulaires=",".join(
                            str(q.get("titulaire", q).get("id"))
                            for q in a["titulaires"]
                        ),
                    )
                )
        for r in t:
            a = r["ligne"]
            if r["siren"] != "213400880" or a["id"] != "2024TR0101":
                continue
            ref = dict(edition=f["nom"], rang=r["rang"], marche=a["id"])
            if a["dateNotification"] != "2024-03-04" or "38755514700066" not in [
                x["titulaire"]["id"] for x in a["titulaires"]
            ]:
                raise ValueError(ref)
            modifs.append(
                dict(
                    **ref,
                    numero=0,
                    date=a["dateNotification"],
                    centimes=cents(a["montant"]),
                )
            )
            for q in a["modifications"]:
                x = q["modification"]
                modifs.append(
                    dict(
                        **ref,
                        numero=x["id"],
                        date=x["dateNotificationModification"],
                        centimes=cents(x.get("montant")),
                    )
                )
            if f["nom"] == "decp-2026.json":
                for q in a["actesSousTraitance"]:
                    x = q["acteSousTraitance"]
                    sous.append(
                        dict(
                            **ref,
                            acte=x["id"],
                            date=x["dateNotification"],
                            siret=x["sousTraitant"]["id"],
                            centimes=cents(x.get("montant")),
                            facture="",
                            reglement="",
                        )
                    )
    for k, t in [
        ("controle", controle),
        ("bourg", bourg),
        ("modifications", modifs),
        ("soustraitance", sous),
    ]:
        ecrire(k + "32.csv", t)


if __name__ == "__main__":
    d = Path(sys.argv[1])
    reconstruire(d)
    tableaux(d)
