"""Revalider les pièces sources avant le rapprochement des objets et des montants."""

from scripts.echantillons import lire, ecrire
from scripts.territoires23 import produire as verifier
from decimal import Decimal
from pathlib import Path
import sys, json, re, hashlib
from scripts.collecte12 import collecter


def cpv(o):
    if isinstance(o, list):
        for x in o:
            yield from cpv(x)
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("PRINCIPAL", "classPrincipale", "cbc:ItemClassificationCode"):
                s = v.get("#text") if isinstance(v, dict) else v
                if re.fullmatch("[0-9]{8}", str(s)):
                    yield str(s)
            yield from cpv(v)


def paires(p):
    pieces = list(verifier(p))
    for t in lire("ouvrages23.csv"):
        a, b = [x for x in pieces if x["origine"] == t["origine"]]

        def lire_avis(x):
            o = json.loads(
                json.loads((p / (x["avis"] + ".json")).read_bytes())["donnees"]
            )
            lieux = o.get("OBJET", {}).get("LIEU_EXEC_LIVR", {})
            return set(cpv(o)), (
                lieux.get("ADRESSE", "") if isinstance(lieux, dict) else ""
            )

        i, l = lire_avis(a)
        j, m = lire_avis(b)
        yield dict(
            territoire=t["territoire"],
            initial=a["avis"],
            suite=b["avis"],
            codes_initiaux=" ".join(sorted(i)),
            codes_suivants=" ".join(sorted(j)),
            intersection=" ".join(sorted(i & j)),
            lieu_initial=l,
            lieu_suite=m,
            indice=t["indice"],
            reserve=t["reserve"],
            source=t["source"],
            equipement_commun="non attesté",
        )


def finances():
    t = {x["seao"]: x for x in lire("clotures23.csv")}
    u = {x["seao"]: x for x in lire("depenses23.csv") if x["rapprochement"] == "1"}
    a = {x["id"]: x for x in lire("recherches24.csv")}
    if set(u) != set(a) or len(u) != 29:
        raise ValueError("population")
    for k, x in u.items():
        r = t[k]
        if Decimal(r["initial_cad"]) + Decimal(x["total_cad"]) != Decimal(
            r["final_cad"]
        ) or not all(
            r["adjudication"] <= d <= r["fin"] for d in x["dates"].split(" | ")
        ):
            raise ValueError(k)
        if k == "1832543":
            assert (
                Decimal(r["initial_cad"]) == 59485
                and Decimal(x["total_cad"]) == Decimal("9483.86")
                and x["dates"] == "2024-04-19"
            )
        if k == "1842831":
            assert (
                Decimal(r["initial_cad"]) == Decimal("20144.25")
                and r["fin"] == "2024-04-27"
            )
        nature = {
            "1832543": "engagement et dépassement concordants",
            "1842831": "contrat initial et date de fin concordants",
            "1843398": "reprise d’avis",
            "1835775": "reprise d’avis",
        }.get(k, "aucune pièce supplémentaire retenue")
        yield dict(
            seao=k,
            reference=x["reference"],
            acte=r["avis"],
            initial=r["initial_cad"],
            addition=x["total_cad"],
            final=r["final_cad"],
            controle=nature,
            complement=a[k]["source"],
            date_reglement="",
            preuve_reglement="",
        )


def suite(p):
    """Recouper la référence communale avec le formulaire publié."""
    identifiant = "26-104294"
    collecter(p, [identifiant])
    b = (p / (identifiant + ".json")).read_bytes()
    h = hashlib.sha256(b).hexdigest()
    d = json.loads(b)
    if (
        h != "2a87ade8c3a0d816a71dd2d5e449b4ca33a13c41d987561d8e73b95c54b8a1ea"
        or d["idweb"] != identifiant
        or d["nomacheteur"] != "Commune de Carcassonne"
        or not d["datelimitereponse"].startswith("2026-11-23T12:00")
        or json.loads(d["donnees"])["FNSimple"]["initial"]["communication"][
            "identifiantInterne"
        ]
        != "26042"
    ):
        raise ValueError(identifiant)
    return dict(
        avis=identifiant,
        reference="26042",
        objet=d["objet"],
        publication=d["dateparution"],
        limite_brute=d["datelimitereponse"],
        sha256=h,
        source="https://www.carcassonne.org/marche-public/travaux-dameliotation-et-dextension-des-reseaux-humides",
        bordereau_obtenu="non",
    )


if __name__ == "__main__":
    ecrire("suite24.csv", [suite(Path(sys.argv[1]))])
    ecrire("actifs24.csv", list(paires(Path(sys.argv[1]))))
    ecrire("soldes24.csv", list(finances()))
