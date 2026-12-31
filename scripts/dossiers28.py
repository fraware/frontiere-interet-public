"""Relire les pièces candidates à leur granularité publiée, sans déduire une exécution."""

import csv, hashlib, json, re, sys
from collections import Counter
from decimal import Decimal
from pathlib import Path
from scripts.echantillons import lire, ecrire, DOSSIER
from scripts.notifications25 import SHA
from scripts.paiements27 import chicago, austin
from scripts.postes27 import charger, produire


def machines():
    t = json.loads((DOSSIER / "instantanes28/machines.json").read_bytes())
    signatures = {a["id"]: a["sha256"] for a in lire("reprise19.csv")}
    archive = set()
    for job, os in [
        ("164005166983", "source"),
        ("164006666211", "22.04"),
        ("164006666137", "24.04"),
    ]:
        data = t[job]
        if os != "source" and not all(
            any(k in l for l in data)
            for k in ("Interfaces ['lo']", "ressources.tar: OK")
        ):
            raise ValueError("isolement")
        lignes = [json.loads(l.split(" ", 2)[2]) for l in data if " {" in l]
        if len(lignes) != 3 or {x["id"]: x["archive"] for x in lignes} != signatures:
            raise ValueError("sources")
        for x in lignes:
            if x["code"] != 0:
                raise ValueError("échec")
            if os != "source":
                archive.add((x["ressources"], x["octets"]))
                yield dict(job=job, ubuntu=os, **x)
    if len(archive) != 1:
        raise ValueError("archives distinctes")


def repas():
    # Figures 6, 7, 10 et 11. Centimes, production livrée comprise une seule fois.
    for (
        page,
        eleves,
        organisation,
        adm,
        fab,
        assemblage,
        distribution,
        encadrement,
        publie,
    ) in [
        (21, 200, "sur place", 112, 377, 0, 72, 273, 833),
        (22, 200, "satellite", 32, 368, 61, 63, 273, 797),
        (24, 500, "sur place", 112, 356, 0, 65, 273, 806),
        (25, 500, "satellite", 32, 340, 61, 65, 273, 771),
    ]:
        s = adm + fab + assemblage + distribution + encadrement
        if abs(s - publie) > 1:
            raise ValueError("écart à instruire")
        yield dict(
            page=page,
            eleves=eleves,
            mode=organisation,
            administration=adm,
            fabrication_ou_livre=fab,
            assemblage=assemblage,
            distribution=distribution,
            encadrement=encadrement,
            somme_centimes=s,
            publie_centimes=publie,
            ecart=s - publie,
        )


def contrats(p):
    import ijson

    ids = ["19-168715", "22-129297", "20-146861", "22-143259", "25-141387"]
    signatures = ["45 000,00", "35 000", "100 000", "70 000", "2025-062"]
    for k, preuve in zip(ids, signatures, strict=True):
        b = (p / "a28" / f"{k}.json").read_bytes()
        x = json.loads(b)
        if x["idweb"] != k or preuve not in x["donnees"]:
            raise ValueError(k)
        yield dict(
            avis=k,
            publication=x["dateparution"],
            cloture=x["datelimitereponse"],
            objet=x["objet"],
            sha256=hashlib.sha256(b).hexdigest(),
            lien="https://www.boamp.fr/pages/avis/?q=idweb:" + k,
        )
    with (p / "national").open("rb") as f:
        if hashlib.file_digest(f, "sha1").hexdigest() != SHA:
            raise ValueError("édition DECP")
        f.seek(0)
        lignes = []
        for i, x in enumerate(ijson.items(f, "marches.item"), 1):
            if str(x.get("acheteur.id"))[:9] not in (
                "218301182",
                "210100533",
            ) or not re.search(
                "curage|bouchage|lampes?|ampoules?|lumineuses?",
                str(x.get("objet")),
                re.I,
            ):
                continue
            for y in x["titulaires"]:
                lignes.append(
                    dict(
                        rang=i,
                        marche=x["id"],
                        notification=x["dateNotification"],
                        acheteur=x["acheteur.id"],
                        objet=x["objet"],
                        titulaire=y["denominationSociale"],
                        identifiant=y["id"],
                        type=y["typeIdentifiant"],
                        montant=x["montant"],
                        mois=x["dureeMois"],
                        source=x["source"],
                    )
                )
    if [a["rang"] for a in lignes] != [309131, 507674]:
        raise ValueError("sélection")
    ecrire("notifications28.csv", lignes)


def paiements(p):
    for nom, fonction in [("chicago", chicago), ("austin", austin)]:
        t, _ = fonction(p)
        if [{k: str(v) for k, v in x.items()} for x in t] != lire(nom + "27.csv"):
            raise ValueError(nom)
    with (p / "cch27").open() as f:
        c = list(csv.DictReader(f))
    for x in lire("chicago27.csv"):
        a = [
            v
            for v in c
            if v["purchase_order_contract_number"] == x["contrat"]
            and v["vendor_id"] == x["fournisseur"]
            and v["vendor_name"] == x["nom"]
            and v["approval_date"]
            and v["approval_date"][:10] <= x["date"]
            and int(v["revision_number"]) > 0
        ]
        a.sort(key=lambda v: (v["approval_date"], int(v["revision_number"])))
        yield dict(
            contrat=x["contrat"],
            bon=x["bon"],
            montant=x["montant_usd"],
            revisions=" ".join(v["revision_number"] for v in a),
            derniere_date=a[-1]["approval_date"][:10] if a else "",
            lien_derniere=a[-1]["contract_pdf"] if a else "",
            facture="",
            reception="",
            solde="",
        )


def suivi():
    src = charger()
    table = {x["reference"]: x for x in src}
    suite = {x["reference"]: x["suite"] for x in produire(src) if x["suite"]}
    if suite != {
        x["reference"]: x["suite"] for x in lire("postes27.csv") if x["suite"]
    }:
        raise ValueError("offres")
    nb = Counter(suite.values())
    for a, b in suite.items():
        x = table[b]
        yield dict(
            initial=a,
            suite=b,
            autres_origines=nb[b] - 1,
            intitule=x["intitule"],
            organisme=x["organisme"],
            vacance=x["date_vacance"],
            nomination="indéterminée",
            prise_de_poste="indéterminée",
            source=(
                "https://www.emploi-territorial.fr/offre/o018260327000977-conseiller-numerique"
                if b == "O018260327000977"
                else "https://choisirleservicepublic.gouv.fr/offre-emploi/" + b + "/"
            ),
        )


if __name__ == "__main__":
    p = Path(sys.argv[1])
    ecrire("transferts28.csv", list(machines()))
    ecrire("cantines28.csv", list(repas()))
    ecrire("revisions28.csv", list(paiements(p)))
    ecrire("emplois28.csv", list(suivi()))
    ecrire("avis28.csv", list(contrats(p)))
