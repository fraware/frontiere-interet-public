"""Parcourir les références explicites eForms du résultat vers les titulaires."""

from pathlib import Path
import json, sys

from collections import defaultdict
from scripts.avis12 import liste
from scripts.registre15 import corpus, charger
from scripts.echantillons import lire, ecrire


def valeur(x):
    if isinstance(x, dict):
        return str(x.get("#text", ""))
    return str(x or "")


def ident(x):
    return valeur(x.get("cbc:ID"))


def refs(x, nom):
    return [ident(r) for r in liste(x.get("efac:" + nom))]


def index(items, cle=ident):
    d = {}
    for x in items:
        k = cle(x)
        if not k or k in d:
            raise ValueError(("Identifiant ambigu", k))
        d[k] = x
    return d


def extraction(d):
    a = json.loads(d["donnees"]).get("EFORMS", {}).get("ContractAwardNotice", {})
    descriptifs = index(liste(a.get("cac:ProcurementProjectLot")))
    for z in liste(a.get("ext:UBLExtensions", {}).get("ext:UBLExtension")):
        ee = z["ext:ExtensionContent"].get("efext:EformsExtension", {})
        res = ee.get("efac:NoticeResult", {})
        companies = index(
            [
                o["efac:Company"]
                for o in liste(
                    ee.get("efac:Organizations", {}).get("efac:Organization")
                )
            ],
            lambda c: ident(c["cac:PartyIdentification"]),
        )
        contracts, tenders, groups = [
            index(liste(res.get("efac:" + key)))
            for key in ("SettledContract", "LotTender", "TenderingParty")
        ]
        for x in liste(res.get("efac:LotResult")):
            status = valeur(x.get("cbc:TenderResultCode"))
            lots = refs(x, "TenderLot")
            lot = lots[0] if len(lots) == 1 else ""
            projet = descriptifs.get(lot, {}).get("cac:ProcurementProject", {})
            titre = " | ".join(valeur(x) for x in liste(projet.get("cbc:Name")))
            base = dict(
                avis=d["idweb"],
                procedure=d["contractfolderid"] or "",
                lot=lot,
                intitule=" ".join(titre.split()),
                resultat=ident(x),
                statut=status,
            )

            def ligne(c="", t="", part="", noms="", etat="incomplet"):
                contrat = contracts.get(c, {})
                return dict(
                    **base,
                    contrat=c,
                    offre=t,
                    groupement=part,
                    titulaires=noms,
                    reference=ident(contrat.get("efac:ContractReference", {})),
                    conclusion=valeur(contrat.get("cbc:IssueDate"))[:10],
                    lecture=etat,
                )

            if status != "selec-w" or not lot or not refs(x, "SettledContract"):
                yield ligne(
                    etat="sans attribution" if status == "clos-nw" else "incomplet"
                )
                continue
            for c in refs(x, "SettledContract"):
                offres = [
                    t
                    for t in refs(contracts.get(c, {}), "LotTender")
                    if t in refs(x, "LotTender")
                ]
                if not offres:
                    yield ligne(c)
                for t in offres:
                    offre = tenders.get(t, {})
                    if (
                        t not in refs(x, "LotTender")
                        or refs(offre, "TenderLot") != [lot]
                        or not refs(offre, "TenderingParty")
                    ):
                        yield ligne(c, t)
                        continue
                    for part in refs(offre, "TenderingParty"):
                        ids = refs(groups.get(part, {}), "Tenderer")
                        noms = [
                            valeur(
                                companies.get(i, {})
                                .get("cac:PartyName", {})
                                .get("cbc:Name")
                            )
                            for i in ids
                        ]
                        if not noms or not all(noms):
                            yield ligne(c, t, part)
                        else:
                            yield ligne(
                                c, t, part, " | ".join(noms), "liens explicites"
                            )


def publier(rep):
    rows = corpus() + lire("suites15.csv") + lire("extension13.csv")
    data = charger(rep, {r["id"] for r in rows})
    for r in rows:
        if (r.get("empreinte_notice") or r.get("empreinte")) and (
            r.get("empreinte_notice") or r.get("empreinte")
        ) != data[r["id"]]["empreinte"]:
            raise ValueError(r["id"])
    out = []
    par_lot = defaultdict(list)
    for k, d in sorted(data.items()):
        if d["nature"] != "ATTRIBUTION":
            continue
        for r in extraction(d):
            out.append(r)
            if r["procedure"] and r["lot"]:
                par_lot[r["procedure"].lower(), r["lot"]].append(r)
    return out, calendrier(data, par_lot)


def calendrier(data, par_lot):
    relecture = {r["id"]: r["classe"] for r in lire("lecture15.csv")}
    notices = {r["id"]: r for r in corpus()}
    rows = []
    for a in lire("calendrier.csv"):
        if a["borne"][:4] != "2027":
            continue
        k = a["id"]
        u = notices[k]["procedure"]
        suite = [
            r
            for r in par_lot.get((u, a["lot"]), [])
            if data[r["avis"]]["dateparution"] >= notices[k]["date"]
        ]
        avis = sorted({r["avis"] for r in suite})
        statut = {r["lecture"] for r in suite}
        events = sorted(
            d["idweb"]
            for d in data.values()
            if u
            and (d["contractfolderid"] or "").lower() == u
            and (d["etat"] == "RECTIFICATIF" or d["nature"] == "ANNULATION")
            and d["dateparution"] >= notices[k]["date"]
        )
        decision = "vérifier le résultat"
        if len(avis) > 1 or len(statut) > 1:
            decision = "plusieurs résultats à départager"
        elif statut == {"sans attribution"}:
            decision = "sans attribution, rechercher une relance"
        elif statut == {"liens explicites"}:
            decision = "contrôler notification et reconductions"
        if events:
            decision = "relire les rectificatifs ou annulations"
        if relecture[k] != "signal":
            decision = "vérifier le périmètre"
        rows.append(
            dict(
                id=k,
                lot=a["lot"],
                acheteur=a["acheteur"],
                secteur=a["secteur"],
                classe=relecture[k],
                borne_initiale=a["borne"],
                calcul=a["calcul"],
                revue=a["revue_six_mois"],
                resultats=" ".join(avis),
                evenements=" ".join(events),
                titulaires=" | ".join(
                    sorted({r["titulaires"] for r in suite if r["titulaires"]})
                ),
                controle=decision,
            )
        )
    return rows


if __name__ == "__main__":
    out, cal = publier(Path(sys.argv[1]))
    ecrire("attributions15.csv", out)
    ecrire("calendrier15.csv", cal)
