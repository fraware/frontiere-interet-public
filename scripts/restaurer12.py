"""Restaurer seulement des ressources de données. Aucun code tiers exécuté."""

from scripts.echantillons import lire, ecrire
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from decimal import Decimal
import sys, sqlite3, json, io, csv, subprocess

FICHIERS = {
    "ecopass": "e2e/data/exemple.csv",
    "docs": "src/backend/core/tests/data/example_reconciliation_basic.csv",
    "grist.numerique.gouv.fr": "sandbox/grist/imports/fixtures/test_encoding_utf8.csv",
    "carbure": "web/elec/fixtures/provision_certificate.csv",
    "fonds-prevention-argile": "public/data/kit-communes-epci.json",
    "archeolog-ia": "data/entities_catalog.json",
    "reglementation-nitrates": "envergo/nitrates/fixtures/initial_referentiels.json",
    "la-plateforme-de-l-inclusion-produit-unifie": "itou/asp/fixtures/asp_INSEE_countries.json",
    "agreste": "notifications.schema.json",
    "ami": "ami/checklist/management/commands/data/F16225.json",
}


def actif(i, b):
    if FICHIERS[i].endswith("csv"):
        rows = list(
            csv.DictReader(
                io.StringIO(b.decode("utf-8-sig")),
                delimiter=";" if i in ["ecopass", "carbure"] else ",",
            )
        )
        if any(None in r or None in r.values() for r in rows):
            raise ValueError(i)
        return rows
    return json.loads(b)


def mesure(i, a):
    if i == "agreste":
        import jsonschema

        validator = jsonschema.Draft7Validator(a)
        if not validator.is_valid(
            {"items": [{"type": "info", "title": "Essai"}]}
        ) or validator.is_valid({"items": [{"type": "info", "title": ""}]}):
            raise ValueError(i)
        return "Notifications valides sur deux exemples contrastés", 1
    if i == "ami":
        ids = {r["id"] for r in a["sections"]}
        if not all(r["section"] in ids for r in a["items"]):
            raise ValueError(i)
        return "Démarches rattachées à une section", len(a["items"])
    if i == "archeolog-ia":
        return "Types archéologiques distincts", len(
            set(r["id"] for r in a["entities"])
        )
    if i == "fonds-prevention-argile":
        return "Identifiants intercommunaux distincts", len(set(a.values()))
    if i == "la-plateforme-de-l-inclusion-produit-unifie":
        return "Codes pays distincts", len({r["fields"]["code"] for r in a})
    if i == "reglementation-nitrates":
        return "Références de fertilisants", sum(
            r["model"] == "nitrates.fertilisant" for r in a
        )
    if i == "docs":
        return "Lignes où les deux indicateurs valent 1", sum(
            r["active_email_checked"] == r["inactive_email_checked"] == "1" for r in a
        )
    if i == "carbure":
        return "Somme energy_amount en 2023 sur exemple décimal français", str(
            sum(
                Decimal(r["energy_amount"].replace(",", "."))
                for r in a
                if r["year"] == "2023"
            )
        )
    if i == "grist.numerique.gouv.fr":
        return "Villes distinctes sous en-tête grec", len({r["Πόλη"] for r in a})
    if i == "ecopass":
        return "Références de produits par catégorie, nombre de catégories", len(
            {r["Catégorie"] for r in a if r["Catégorie"]}
        )
    raise ValueError(i)


def essai(i, b):
    a = actif(i, b)
    resultat = mesure(i, a)
    with TemporaryDirectory() as tmp:
        p = Path(tmp) / "etat.sqlite"
        db = sqlite3.connect(p)
        db.execute("create table etat (contenu text)")
        db.execute("insert into etat values (?)", (json.dumps(a, ensure_ascii=False),))
        db.commit()
        sauvegarde = "\n".join(db.iterdump())
        db.close()
        p.unlink()
        db = sqlite3.connect(p)
        db.executescript(sauvegarde)
        retour = json.loads(db.execute("select contenu from etat").fetchone()[0])
        db.close()
        if a != retour or mesure(i, retour) != resultat:
            raise ValueError(i)
    return resultat


def verifier(base):
    for r in lire("reprises.csv"):
        i = r["id"]
        if i not in FICHIERS:
            continue
        url = r["guide"].rsplit("/", 1)[0] + "/" + FICHIERS[i]
        data = subprocess.check_output(["curl", "-fsSL", "--max-time", "60", url])
        if base and (base / i / "piece").read_bytes() != data:
            raise ValueError(i)
        test, n = essai(i, data)
        yield dict(
            id=i,
            revision=r["revision"],
            source=url,
            sha256=sha256(data).hexdigest(),
            octets=len(data),
            operation=test,
            resultat=n,
            restauration="identique",
            application="non testée",
        )


if __name__ == "__main__":
    ecrire(
        "restaurations.csv",
        list(verifier(Path(sys.argv[1]) if len(sys.argv) > 1 else None)),
    )
