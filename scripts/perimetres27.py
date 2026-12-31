"""Concordances documentaires des avis candidats. Une lacune impose une abstention."""

from pathlib import Path
import sys, json, hashlib, re
from scripts.echantillons import lire, ecrire
from scripts.collecte12 import collecter
from scripts.fonctions26 import normaliser, signature
from scripts.identites26 import valide


def liste(v):
    return v if isinstance(v, list) else [v] if v else []


def texte(v):
    return v.get("#text", "") if isinstance(v, dict) else str(v or "")


def chemin(v, *cles):
    for k in cles:
        v = v.get(k, {}) if isinstance(v, dict) else {}
    return texte(v)


def unite(v):
    v = texte(v).strip()
    if valide(v):
        return v[:9]
    if (
        re.fullmatch("[0-9]{9}", v)
        and sum(sum(map(int, str(int(c) * (1 + i % 2)))) for i, c in enumerate(v)) % 10
        == 0
    ):
        return v
    return ""


def joint(*valeurs):
    return normaliser(" ".join(texte(v) for v in valeurs))


def lire_avis(x):
    d = json.loads(x["donnees"])
    lieux = []
    lots = []
    codes = []
    siren = ""
    mono = False
    if "IDENTITE" in d:
        siren = unite(d["IDENTITE"].get("CODE_IDENT_NATIONAL"))
        o = d["OBJET"]
        z = o.get("LIEU_EXEC_LIVR", {})
        lieux.append(joint(z.get("ADRESSE"), z.get("CP"), z.get("VILLE")))
        codes = [c.get("PRINCIPAL") for c in liste(o.get("CPV"))]
        mono = "NON" in o.get("DIV_EN_LOTS", {})
        for a in liste(o.get("LOTS", {}).get("LOT")):
            lots.append(joint(a.get("INTITULE") or a.get("DESCRIPTION")))
            lieux.append(joint(a.get("LIEU_PRINCIPAL")))
    elif "FNSimple" in d:
        siren = unite(d["FNSimple"]["organisme"].get("codeIdentificationNational"))
        a = d["FNSimple"]["initial"]
        o = a["natureMarche"]
        lieux.append(joint(o.get("lieuExecution")))
        codes = [chemin(o, "codeCPV", "objetPrincipal", "classPrincipale")]
        mono = "non" in o.get("lotsMarche", {})
        for z in liste(a.get("lots", {}).get("lot")):
            lots.append(joint(z.get("description")))
            lieux.append(joint(z.get("lieuExecutionLivraison")))
    elif "MAPA" in d:
        z = d["MAPA"]["initial"]["description"].get("lieuExecution", {})
        lieux.append(joint(chemin(z, "voie", "nomvoie"), z.get("cp"), z.get("ville")))
    else:
        o = d["EFORMS"]["ContractNotice"]
        ident = chemin(
            o, "cac:ContractingParty", "cac:Party", "cac:PartyIdentification", "cbc:ID"
        )
        ext = o["ext:UBLExtensions"]["ext:UBLExtension"]["ext:ExtensionContent"][
            "efext:EformsExtension"
        ]
        for c in liste(ext["efac:Organizations"]["efac:Organization"]):
            a = c.get("efac:Company", {})
            if ident and chemin(a, "cac:PartyIdentification", "cbc:ID") == ident:
                siren = unite(chemin(a, "cac:PartyLegalEntity", "cbc:CompanyID"))
        for lot in liste(o.get("cac:ProcurementProjectLot")):
            a = lot["cac:ProcurementProject"]
            lots.append(joint(a.get("cbc:Name")))
            codes.append(
                chemin(
                    a, "cac:MainCommodityClassification", "cbc:ItemClassificationCode"
                )
            )
            for v in liste(a.get("cac:RealizedLocation")):
                z = v.get("cac:Address", {})
                lieux.append(
                    joint(
                        z.get("cbc:StreetName"),
                        z.get("cbc:PostalZone"),
                        z.get("cbc:CityName"),
                    )
                )
    lieux = sorted(
        {
            v
            for v in lieux
            if len(v) >= 6
            and v not in ("plusieurs lieux", "divers lieux", "voir dce", "voir cctp")
        }
    )
    cpv = sorted({texte(v) for v in codes if re.fullmatch("[0-9]{8}", texte(v))})
    return dict(
        avis=x["idweb"],
        siren=siren,
        cpv=" ".join(cpv),
        lieux=" | ".join(lieux),
        lots=len(lots) if lots else 1 if mono else "",
        type_lots="unique" if mono and not lots else "décrit" if lots else "",
        empreinte_lots=(
            hashlib.sha256(json.dumps(sorted(lots)).encode()).hexdigest()
            if lots and all(lots)
            else ""
        ),
    )


def comparer(x, a, b):
    def egal(k):
        return int(a[k] == b[k]) if a[k] and b[k] else ""

    lots = egal("empreinte_lots")
    if a["type_lots"] == b["type_lots"] == "unique":
        lots = 1
    elif a["lots"] and b["lots"] and a["lots"] != b["lots"]:
        lots = 0
    sig = signature(x["initial"])[:2] == signature(x["suivant"])[:2]
    valeurs = [egal("siren"), egal("lieux"), lots, egal("cpv"), int(sig)]
    return dict(
        origine=x["origine"],
        retour=x["retour"],
        siren=valeurs[0],
        lieux=valeurs[1],
        lots=lots,
        cpv=valeurs[3],
        fonction=int(sig),
        bilan=(
            "écart à examiner"
            if 0 in valeurs
            else "incomplet" if "" in valeurs else "concordance"
        ),
    )


def produire(p):
    t = lire("avis26.csv")
    collecter(p, [x["avis"] for x in t])
    index = {}
    for x in t:
        k = x["avis"]
        b = (p / (k + ".json")).read_bytes()
        if hashlib.sha256(b).hexdigest() != x["sha256"]:
            raise ValueError(k)
        a = lire_avis(json.loads(b))
        if a["avis"] != k:
            raise ValueError(k)
        index[k] = a
    ecrire("perimetres27.csv", list(index.values()))
    ecrire(
        "paires27.csv",
        [
            comparer(x, index[x["origine"]], index[x["retour"]])
            for x in lire("candidats26.csv")
        ],
    )


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
