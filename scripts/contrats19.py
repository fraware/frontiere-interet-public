"""Relecture par lot. Les reconductions simulées ne sont jamais imputées."""

from scripts.identites17 import liste, valeur
from scripts.registre15 import charger, collecter, corpus, normaliser
from scripts.echantillons import lire, ecrire
from scripts.fenetres11 import ajouter
from pathlib import Path
from datetime import date
import re, sys, json
from collections import defaultdict


def champs(x, k):
    if isinstance(x, list):
        for y in x:
            yield from champs(y, k)
    if isinstance(x, dict):
        for a, v in x.items():
            if a == k:
                yield v
            else:
                yield from champs(v, k)


def deplier(d):
    doc = json.loads(d["donnees"])
    if "EFORMS" not in doc:
        lots = [
            a
            for k in ("LOT", "lot")
            for z in champs(doc, k)
            for a in liste(z)
            if isinstance(a, dict)
        ]
        if not lots:
            lots = [
                a
                for a in champs(doc, "lots")
                if isinstance(a, list)
                for a in a
                if isinstance(a, dict)
            ]
        lieu = next(
            champs(doc, "lieuExecution"), next(champs(doc, "LIEU_EXEC_LIVR"), {})
        )
        if isinstance(lieu, dict):
            lieu = lieu.get("ADRESSE", "")
        for i, r in enumerate(lots or [{}], 1):
            lot = str(
                r.get("NUM")
                or r.get("numLot")
                or ("position " + str(i) if lots else "avis")
            )
            titre = r.get("INTITULE") or r.get("description") or d.get("objet") or ""
            yield lot, dict(
                titre=titre,
                nuts=next(champs(doc, "codeNUTS"), ""),
                lieu=r.get("lieuExecutionLivraison") or r.get("LIEU_PRINCIPAL") or lieu,
                sha256=d["empreinte"],
            )
        return
    a = json.loads(d["donnees"]).get("EFORMS", {}).get("ContractNotice", {})
    for l in liste(a.get("cac:ProcurementProjectLot")):
        p = l["cac:ProcurementProject"]
        lieux = sorted(
            {
                valeur(z.get("cac:Address", {}).get("cbc:CountrySubentityCode"))
                for z in liste(p.get("cac:RealizedLocation"))
            }
            - {""}
        )
        ext = p.get("cac:ContractExtension") or {}
        txt = " ".join(
            valeur(y.get("cbc:Description"))
            for x in liste(ext.get("cac:Renewal"))
            for y in liste(x.get("cac:Period"))
        )
        yield valeur(l["cbc:ID"]), dict(
            titre=valeur(p.get("cbc:Name")),
            nuts=" ".join(lieux),
            maximum=ext.get("cbc:MaximumNumberNumeric", ""),
            texte=normaliser(txt),
            sha256=d["empreinte"],
        )


def calendrier(rows, index):
    for r in rows:
        x = index[r["id"]][r["lot"]]
        fin = date.fromisoformat(r["borne"])
        t = x["texte"]
        bornes = []
        regle = "aucune durée additionnelle imputée"
        if (
            "3 periodes de 12 mois" in t
            and "31 12 2030" in t
            and fin == date(2027, 12, 31)
        ):
            regle = "trois périodes de douze mois, plafond commun"
            bornes = [ajouter(fin, 12 * i) for i in (1, 2, 3)]
        elif "reconductible 3 x 12mois" in t and r["mois"] == "12":
            regle = "trois périodes de douze mois"
            bornes = [ajouter(fin, 12 * i) for i in (1, 2, 3)]
        elif "tacite" in t and "1 mois avant" in t:
            regle = "préavis un mois, durée ultérieure inconnue"
        yield dict(
            id=r["id"],
            lot=r["lot"],
            acheteur=r["acheteur"],
            debut=r["debut_prevu"],
            borne=r["borne"],
            type_borne=r["calcul"],
            mention=r["renouvellement"],
            maximum=x["maximum"],
            regle=regle,
            preavis_initial=ajouter(fin, -1) if regle.startswith("préavis") else "",
            options=" ".join(map(str, bornes)),
            revues=" ".join(str(ajouter(z, -6)) for z in [fin] + bornes),
            source=r["source"],
            sha256=x["sha256"],
        )


def cohort(index):
    at = defaultdict(list)
    for r in lire("attributions15.csv"):
        if r["procedure"]:
            at[r["procedure"], r["lot"]].append(r)
    for r in lire("liaisons18.csv"):
        for s in ("a", "b"):
            k = r["consultation_" + s]
            u = r["procedure_" + s]
            for lot, x in index[k].items():
                rows = at[u, lot]
                yield dict(
                    avant=r["consultation_a"],
                    apres=r["consultation_b"],
                    phase=s,
                    acheteur=r["acheteur"],
                    fonction=r["fonction"],
                    consultation=k,
                    procedure=u,
                    lot=lot,
                    titre=" ".join(x["titre"].split()),
                    nuts=x["nuts"],
                    lieu=x.get("lieu", ""),
                    avis=" ".join(sorted({a["avis"] for a in rows})),
                    references=" ".join(
                        sorted({a["reference"] for a in rows if a["reference"]})
                    ),
                    titulaires=" | ".join(
                        sorted({a["titulaires"] for a in rows if a["titulaires"]})
                    ),
                    sha256=x["sha256"],
                )


def transitions(lots):
    def fonction(t):
        return re.sub(r"^lot n ?\d+ ", "", normaliser(t))

    for a in lots:
        if (
            a["phase"] != "a"
            or not a["titulaires"]
            or not a["nuts"]
            or not fonction(a["titre"])
        ):
            continue

        def meme(b):
            return (
                b["avant"] == a["avant"]
                and b["apres"] == a["apres"]
                and b["nuts"] == a["nuts"]
                and fonction(b["titre"]) == fonction(a["titre"])
            )

        pair = [x for x in lots if meme(x)]
        if len(pair) != 2:
            continue
        for b in pair:
            if b["phase"] != "b" or not b["titulaires"]:
                continue
            noms = [set(x["titulaires"].split(" | ")) for x in (a, b)]
            yield dict(
                acheteur=a["acheteur"],
                fonction=fonction(a["titre"]),
                nuts=a["nuts"],
                **{
                    k + "_" + s: x[k]
                    for s, x in [("a", a), ("b", b)]
                    for k in ("avis", "lot", "references", "titulaires")
                },
                maintenus=" | ".join(sorted(set.intersection(*noms))),
                exploitation="inconnue",
            )


if __name__ == "__main__":
    p = Path(sys.argv[1])
    cal = lire("calendrier.csv")
    ids = {x["id"] for x in cal} | {
        r["consultation_" + s] for r in lire("liaisons18.csv") for s in "ab"
    }
    collecter(p, sorted(ids))
    data = charger(p, ids)
    refs = {x["id"]: x["empreinte_notice"] for x in corpus()}
    if any(v["empreinte"] != refs[k] for k, v in data.items()):
        raise ValueError("notice modifiée")
    index = {k: dict(deplier(d)) for k, d in data.items()}
    ecrire("temps19.csv", list(calendrier(cal, index)))
    lots = list(cohort(index))
    ecrire("lots19.csv", lots)
    ecrire("transitions19.csv", list(transitions(lots)))
