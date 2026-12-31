"""Contrôle croisé des mentions par acheteur, référence, calendrier et titulaire."""

from scripts.identites17 import liste, valeur, valide, charger
from scripts.echantillons import lire, ecrire
from pathlib import Path
from datetime import date
import json, re, sys, hashlib
from collections import defaultdict


def cle(r):
    return tuple(r[k] for k in ("avis", "lot", "contrat", "offre"))


def numero(s):
    return re.sub("[^0-9A-Z]", "", s.upper())


def acheteur(d):
    a = json.loads(d["donnees"])["EFORMS"]["ContractAwardNotice"]

    def ident(c):
        return valeur(c.get("cac:PartyIdentification", {}).get("cbc:ID"))

    ids = {ident(t["cac:Party"]) for t in liste(a["cac:ContractingParty"])}
    nums = set()
    for z in liste(a["ext:UBLExtensions"]["ext:UBLExtension"]):
        for o in liste(
            z["ext:ExtensionContent"]
            .get("efext:EformsExtension", {})
            .get("efac:Organizations", {})
            .get("efac:Organization")
        ):
            c = o["efac:Company"]
            if ident(c) in ids:
                n = re.sub(
                    r"\s",
                    "",
                    valeur(c.get("cac:PartyLegalEntity", {}).get("cbc:CompanyID")),
                )
                if valide(n):
                    nums.add(n[:9])
    return next(iter(nums)) if len(nums) == 1 else ""


def produire(bo, rep):
    rows = lire("annuaire19.csv")
    attrs = {cle(a): a for a in lire("attributions15.csv")}
    notices = charger(bo, {r["avis"] for r in rows})
    buyers = {k: acheteur(d) for k, d in notices.items()}
    idx = defaultdict(list)
    sources = json.load(open("demande/decp.json"))
    refs = {numero(attrs[cle(r)]["reference"]) for r in rows}
    # Gel des seuls millésimes relus. Interdire un résultat silencieusement partiel.
    for m in [
        "2025-01",
        "2025-02",
        "2025-03",
        "2025-04",
        "2025-05",
        "2025-06",
        "2025-07",
        "2025-08",
        "2025-09",
        "2025-10",
        "2026-01",
        "2026-02",
        "2026-03",
        "2026-04",
        "2026-05",
        "2026-06",
        "2026-07",
        "2026-08",
    ]:
        f = rep / f"decp-{m}.json"
        b = f.read_bytes()
        if hashlib.sha256(b).hexdigest() != sources[m]["extrait"]["sha256"]:
            raise ValueError(m)
        print(m, flush=True)
        for j, r in enumerate(json.loads(b)["marches"]["marche"], 1):
            n = numero(str(r.get("id") or ""))
            if n and n in refs:
                idx[n].append((f"{m}/{j}", r))
    out = []
    for row in rows:
        k = cle(row)
        a = attrs[k]
        s = row["siren_propose"] or row["nouveau"]
        buyer = buyers[k[0]]
        matches = []
        ids = set()
        for ref, r in idx[numero(a["reference"])]:
            if not buyer or str(r["acheteur"]["id"])[:9] != buyer:
                continue
            try:
                delta = (
                    date.fromisoformat(r["dateNotification"])
                    - date.fromisoformat(a["conclusion"])
                ).days
            except (ValueError, TypeError, KeyError):
                continue
            if abs(delta) > 45:
                continue
            matches.append(ref)
            for t in r["titulaires"]:
                u = t["titulaire"]
                v = str(u.get("id"))
                if u.get("typeIdentifiant") == "SIRET" and len(v) == 14 and valide(v):
                    ids.add(v[:9])
        etat = "sans rapprochement" if not matches else "à examiner"
        if s and s in ids:
            etat = "proposition présente au contrat candidat"
        if (
            not s
            and len(ids) == 1
            and a["titulaires"] == row["nom"]
            and sum(1 for x in attrs if x[:3] == k[:3]) == 1
        ):
            etat = "candidat unique à contrôler"
        out.append(
            dict(
                zip(("avis", "lot", "contrat", "offre"), k),
                nom=row["nom"],
                proposition=s,
                acheteur=buyer,
                reference=a["reference"],
                conclusion=a["conclusion"],
                decp=" | ".join(matches),
                siren_decp=" | ".join(sorted(ids)),
                etat=etat,
            )
        )
    return out


if __name__ == "__main__":
    ecrire("recoupement20.csv", produire(*map(Path, sys.argv[1:])))
