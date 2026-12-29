"""Recherche de l'unité légale de l'acheteur, sans imputation du siège comme signataire."""

from scripts.recoupement20 import lire, ecrire, liste, valeur, charger, valide
from pathlib import Path
import json, re, sys, hashlib, subprocess
from urllib.parse import quote
from scripts.suivi_sepia import normaliser


def noms(d):
    a = json.loads(d["donnees"])["EFORMS"]["ContractAwardNotice"]

    def ident(c):
        return valeur(c.get("cac:PartyIdentification", {}).get("cbc:ID"))

    ids = {ident(t["cac:Party"]) for t in liste(a["cac:ContractingParty"])}
    for z in liste(a["ext:UBLExtensions"]["ext:UBLExtension"]):
        for o in liste(
            z["ext:ExtensionContent"]
            .get("efext:EformsExtension", {})
            .get("efac:Organizations", {})
            .get("efac:Organization")
        ):
            c = o["efac:Company"]
            if ident(c) in ids:
                adr = c.get("cac:PostalAddress", {})
                yield (
                    valeur(c["cac:PartyName"]["cbc:Name"]),
                    valeur(adr.get("cbc:PostalZone")),
                    valeur(adr.get("cbc:CityName")),
                    valeur(c.get("cac:PartyLegalEntity", {}).get("cbc:CompanyID")),
                )


def produire(p):
    rows = [x for x in lire("recoupement20.csv") if not x["acheteur"]]
    bo = charger(p / "bo", sorted({x["avis"] for x in rows}))
    for r in rows:
        d = bo[r["avis"]]
        org = list(noms(d))
        if len(org) != 1:
            org = [tuple(" | ".join(v) for v in zip(*org))]
        yield dict(
            avis=r["avis"],
            lot=r["lot"],
            contrat=r["contrat"],
            offre=r["offre"],
            titulaire=r["nom"],
            nom=org[0][0],
            cp=org[0][1],
            ville=org[0][2],
            brut=org[0][3],
            sha256=d["empreinte"],
        )


def requete(n):
    q = normaliser(n)
    # Correspondances documentaires relues dans l'Annuaire. Vérifier ensuite
    # l'existence et le statut, sans conclure sur l'établissement signataire.
    pistes = {
        "smaep valence valderies": "200085215",
        "comite de concertation et de coordination de l apprentissage du btp": "775683220",
        "syndicat mixte du pole metropolitain le mans sarthe": "200051944",
        "groupement d interet economique lpa splm": "953451663",
        "ch de saint brieuc paimpol treguier etablissement support du ght d armor": "262200090",
        "epa shom": "130003981",
        "syndicat departemental d energies de la manche": "255002883",
        "syndicat audois d energies et du numerique": "200026789",
        "sftrf": "962504049",
        "c de cattenom et environs": "245700695",
        "chu de lille es du ght hpgl": "265906719",
        "chu de lille es du ght lmfi": "265906719",
        "la regie eau du grand lyon": "913866331",
        "communaute d agglomeration accm": "241300417",
        "commune les belleville": "200084606",
        "assistance publique hopitaux de marseille": "261300081",
        "ca du pays de dreux": "200040277",
        "amiens metropole": "248000531",
        "service departemental d incendie et de secours des yvelines": "287800536",
        "communaute d agglomeration pays basque": "200067106",
        "sicoval communaute d agglomeration": "243100633",
        "communaute d agglomeration vichy communaute": "200071363",
    }
    if q in pistes:
        return pistes[q]
    q = re.sub(
        "^(conseil departemental (du |de l |d |de )?|departement (du |de l |d |de ))",
        "departement ",
        q,
    )
    q = re.sub("^(ville de |ville d |mairie de |mairie )", "commune ", q)
    return {
        "sdec energie": "200045938",
        "sis 2b": "282000025",
        "sdmis": "286912001",
        "syndicat des energies et de l amenagement numerique de la haute savoie syane": "257400085",
        "syane": "257400085",
    }.get(q, q)


def chercher(p, n):
    u = (
        "https://recherche-entreprises.api.gouv.fr/search?q="
        + quote(requete(n))
        + "&per_page=10"
    )
    f = p / hashlib.sha256(u.encode()).hexdigest()[:20]
    if not f.exists() and subprocess.call(
        ["curl", "-fsSL", "--max-time", "24", "--retry", "1", u, "-o", str(f)]
    ):
        return u, "", []
    b = f.read_bytes()
    return u, hashlib.sha256(b).hexdigest(), json.loads(b)["results"]


def canon(n):
    q = normaliser(n)
    q = re.sub("^(conseil departemental|departement) ", "departement ", q)
    q = re.sub("^(ville|mairie) ", "commune ", q)
    return " ".join(
        x
        for x in q.split()
        if x not in {"l", "le", "la", "du", "d", "de", "des", "les"}
    )


def analyse(p):
    t = list(produire(p))
    out = []
    table = {}
    for r in t:
        nums = set()
        preuves = []
        missing = False
        for n in r["nom"].split(" | "):
            u, h, v = chercher(p, n)
            possibles = set()
            for x in v:
                s = x["siren"]
                if not valide(s) or x["etat_administratif"] != "A":
                    continue
                agree = canon(n) == canon(x["nom_raison_sociale"] or "") or (
                    len(n) >= 4 and canon(n) == canon(x["sigle"] or "")
                )
                if requete(n) == s or (
                    agree and str(x.get("nature_juridique", "")).startswith(("7", "4"))
                ):
                    possibles.add(s)
            if len(possibles) == 1:
                nums.update(possibles)
            else:
                missing = True
            preuves.append(
                dict(
                    nom=n,
                    methode=(
                        "piste relue par identifiant"
                        if requete(n).isdigit()
                        else "nom ou sigle"
                    ),
                    denomination=" | ".join(
                        str(x.get("nom_raison_sociale") or "")
                        for x in v
                        if x["siren"] in possibles
                    ),
                    url=u,
                    sha256=h,
                    candidats=" | ".join(sorted(possibles)),
                )
            )
        out.append(
            {
                **r,
                "pistes": " | ".join(sorted(nums)),
                "siren_propose": (
                    next(iter(nums)) if len(nums) == 1 and not missing else ""
                ),
                "etat": (
                    "unité candidate"
                    if len(nums) == 1 and not missing
                    else "groupement ou identité à vérifier"
                ),
            }
        )
        for x in preuves:
            table[x["nom"]] = x
    return out, list(table.values())


if __name__ == "__main__":
    t, sources = analyse(Path(sys.argv[1]))
    ecrire("acheteurs21.csv", t)
    ecrire("sources_acheteurs21.csv", sources)
