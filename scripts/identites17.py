"""Ne retenir un numéro que si le titulaire est univoque dans le résultat publié."""

from collections import defaultdict
from pathlib import Path
import json, re, sys
from scripts.attributions15 import extraction, liste, valeur
from scripts.registre15 import corpus, charger
from scripts.echantillons import lire, ecrire
from scripts.collecte12 import collecter


def valide(x):
    if len(x) not in (9, 14) or not re.fullmatch("[0-9]+", x) or len(set(x)) == 1:
        return False
    return sum(
        sum(map(int, str(int(n) * (1 + i % 2)))) for i, n in enumerate(x[::-1])
    ) % 10 == 0 and (len(x) == 9 or valide(x[:9]))


def produire(rep):
    table = defaultdict(list)
    for r in lire("attributions15.csv"):
        table[r["avis"]].append(r)
    refs = {
        r["id"]: r.get("empreinte_notice") or r.get("empreinte")
        for r in corpus() + lire("suites15.csv") + lire("extension13.csv")
    }
    refs.update({r["id"]: r["empreinte"] for r in lire("lecture15.csv")})
    data = charger(rep, table)
    for k, rows in table.items():
        d = data[k]
        if d["empreinte"] != refs[k] or list(extraction(d)) != rows:
            raise ValueError(k)
        a = json.loads(d["donnees"])["EFORMS"]["ContractAwardNotice"]
        names = defaultdict(set)
        for z in liste(a["ext:UBLExtensions"]["ext:UBLExtension"]):
            for o in liste(
                z["ext:ExtensionContent"]
                .get("efext:EformsExtension", {})
                .get("efac:Organizations", {})
                .get("efac:Organization")
            ):
                c = o["efac:Company"]
                nom = valeur(c.get("cac:PartyName", {}).get("cbc:Name"))
                names[nom].add(
                    valeur(c.get("cac:PartyLegalEntity", {}).get("cbc:CompanyID"))
                )
        for r in rows:
            if not r["titulaires"]:
                continue
            for nom in r["titulaires"].split(" | "):
                ids = names[nom]
                x = next(iter(ids)) if len(ids) == 1 else ""
                num = re.sub(r"\s", "", x)
                origin = (
                    "numéro déclaré, contrôle arithmétique"
                    if valide(num)
                    else "non résolu"
                )
                if not valide(num):
                    num = ""
                if (
                    nom == "SGA INDUSTRIES"
                    and k in ("24-62652", "26-19514")
                    and not num
                ):
                    num = "42424601500020"
                    origin = "candidat par nom et adresse"
                if k == "24-144819" and nom == "SUEZ Smart Solutions" and not num:
                    num = "50956139500013"
                    origin = "DECP 2024-12 rang 87155 et BODACC"
                yield dict(
                    avis=k,
                    lot=r["lot"],
                    contrat=r["contrat"],
                    offre=r["offre"],
                    nom=nom,
                    siren=num[:9],
                    siret=num if len(num) == 14 else "",
                    qualification=origin,
                    source="https://www.boamp.fr/pages/avis/?q=idweb:" + k,
                )


if __name__ == "__main__":
    p = Path(sys.argv[1])
    collecter(p, sorted({r["avis"] for r in lire("attributions15.csv")}))
    ecrire("identites17.csv", list(produire(p)))
