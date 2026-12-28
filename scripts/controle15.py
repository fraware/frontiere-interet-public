"""Contrôle croisé des résultats récents et seconde mesure des dix ressources."""

from scripts.echantillons import lire, ecrire
from scripts.suivi_sepia import normaliser
from scripts.restaurer12 import essai
from pathlib import Path
from hashlib import sha256
from decimal import Decimal
import re, subprocess, sqlite3, csv, io, json, sys


def actes(pdf):
    rows = lire("attributions15.csv")
    for r in lire("suites15.csv"):
        if r["nature"] != "ATTRIBUTION":
            continue
        p = pdf / (r["id"] + ".pdf")
        t = normaliser(
            subprocess.check_output(["pdftotext", "-layout", str(p), "-"]).decode()
        )
        assoc = [a for a in rows if a["avis"] == r["id"]]
        if (
            not assoc
            or not r["procedure"]
            or any(
                normaliser(x) not in t
                for x in [r["procedure"], "Annonce n° " + r["id"]]
            )
        ):
            raise ValueError(p)
        for a in assoc:
            parts = [a["lot"]]
            if a["lecture"] == "liens explicites":
                if not a["conclusion"] or not a["titulaires"]:
                    raise ValueError(a)
                parts.extend(a["titulaires"].split(" | "))
                parts.append(" ".join(reversed(a["conclusion"].split("-"))))
            elif a["lecture"] == "sans attribution":
                parts.append("Aucun lauréat")
            else:
                raise ValueError(a)
            if a["procedure"].lower() != r["procedure"] or any(
                normaliser(x) not in t for x in parts
            ):
                raise ValueError((p, parts))
        yield dict(
            id=r["id"],
            consultations=" ".join(
                a["id"]
                for y in range(2023, 2026)
                for a in lire(f"notices{y}.csv")
                if a["procedure"] == r["procedure"] and a["stade"] == "consultation"
            ),
            date=r["date"],
            lignes=len(assoc),
            sans_attribution=sum(a["lecture"] == "sans attribution" for a in assoc),
            pdf="https://www.boamp.fr/telechargements/FILES/PDF/"
            + r["date"][:7].replace("-", "/")
            + "/"
            + p.name,
            sha256=sha256(p.read_bytes()).hexdigest(),
        )


def seconde(i, b):
    # Calcul relationnel par JSON1, distinct de la restauration de la première série.
    t = b.decode("utf-8-sig")
    if i in ("carbure", "ecopass", "docs", "grist.numerique.gouv.fr"):
        rows = list(
            csv.reader(
                io.StringIO(t), delimiter=";" if i in ("carbure", "ecopass") else ","
            )
        )
        t = json.dumps(
            [dict(zip(rows[0], r, strict=True)) for r in rows[1:]], ensure_ascii=False
        )
    if i == "agreste":
        spec = json.loads(t)["properties"]["items"]["items"]
        return int(
            set(spec["required"]) == {"type", "title"}
            and "info" in spec["properties"]["type"]["enum"]
            and spec["properties"]["title"]["minLength"] == 1
        )
    if i == "carbure":
        for r in json.loads(t):
            if Decimal(r["energy_amount"].replace(",", ".")).as_tuple().exponent < -3:
                raise ValueError("Précision")
    expressions = {
        "ami": """select count(*) from json_each(?1,'$.items') i where exists (select 1 from json_each(?1,'$.sections') s where s.value->>'id'=i.value->>'section')""",
        "archeolog-ia": "select count(distinct value->>'id') from json_each(?1,'$.entities')",
        "fonds-prevention-argile": "select count(distinct value) from json_each(?1)",
        "la-plateforme-de-l-inclusion-produit-unifie": "select count(distinct value->>'$.fields.code') from json_each(?1)",
        "reglementation-nitrates": "select count(*) from json_each(?1) where value->>'model'='nitrates.fertilisant'",
        "docs": "select count(*) from json_each(?1) where value->>'active_email_checked'='1' and value->>'inactive_email_checked'='1'",
        "grist.numerique.gouv.fr": "select count(distinct value->>'Πόλη') from json_each(?1)",
        "ecopass": "select count(distinct nullif(value->>'Catégorie','')) from json_each(?1)",
        "carbure": "select sum(milli(value->>'energy_amount')) from json_each(?1) where value->>'year'='2023'",
    }
    db = sqlite3.connect(":memory:")
    try:
        db.create_function(
            "milli", 1, lambda s: int(Decimal(s.replace(",", ".")) * 1000)
        )
        v = db.execute(expressions[i], (t,)).fetchone()[0]
        return Decimal(v) / 1000 if i == "carbure" else v
    finally:
        db.close()


def technique(base):
    for r in lire("restaurations.csv"):
        i = r["id"]
        p = base / i
        b = p.read_bytes()
        if len(b) != int(r["octets"]) or sha256(b).hexdigest() != r["sha256"]:
            raise ValueError(i)
        _, v = essai(i, b)
        v2 = seconde(i, b)
        if Decimal(str(v)) != Decimal(str(v2)) or Decimal(str(v)) != Decimal(
            r["resultat"]
        ):
            raise ValueError((i, v, v2))
        yield dict(
            id=i,
            revision=r["revision"],
            operation=r["operation"],
            restauration=v,
            seconde_mesure=v2,
            methode="inspection des contraintes" if i == "agreste" else "SQLite JSON1",
            source=r["source"],
            sha256=r["sha256"],
        )


def verifier_formulaires(pdf):
    rows = lire("formulaires15.csv")
    for k in sorted({r["avis"] for r in rows if r["format"] == "FNSimple"}):
        p = pdf / (k + ".pdf")
        brut = subprocess.check_output(["pdftotext", "-layout", str(p), "-"]).decode()
        t = normaliser(re.sub(r"(?m)^\s*\d+/\d+\s*$", " ", brut))
        if normaliser("Annonce n° " + k) not in t:
            raise ValueError(k)
        assoc = [r for r in rows if r["avis"] == k]
        for r in assoc:
            noms = r["titulaires"].split(" | ") if r["titulaires"] else [r["lecture"]]
            if any(normaliser(n) not in t for n in noms):
                raise ValueError((k, noms))
        yield dict(id=k, lignes=len(assoc), sha256=sha256(p.read_bytes()).hexdigest())


if __name__ == "__main__":
    a = list(actes(Path(sys.argv[1])))
    b = list(technique(Path(sys.argv[2])))
    if len(a) != 14 or len(b) != 10:
        raise ValueError("Périmètre")
    f = list(verifier_formulaires(Path(sys.argv[1])))
    if len(f) != 67:
        raise ValueError("Formulaires")
    ecrire("pdf15.csv", f)
    ecrire("actes15.csv", a)
    ecrire("technique15.csv", b)
