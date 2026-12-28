"""Relecture interne de la sélection BOAMP. Un avis, une ligne, sans modifier la série gelée."""

import re, json, sys
from pathlib import Path
from hashlib import sha256
from concurrent.futures import ThreadPoolExecutor
from scripts.echantillons import lire, ecrire
from scripts.collecte12 import appel, collecter
from scripts.suivi_sepia import normaliser

FIN = "2026-12-27"


def corpus():
    return [r for y in range(2023, 2026) for r in lire(f"notices{y}.csv")]


def collecter_suites(rep):
    rows = corpus()
    ids = {r["id"] for r in rows}
    uu = sorted({r["procedure"] for r in rows if r["procedure"]})
    if any(not re.fullmatch("[a-f0-9-]{36}", u) for u in uu):
        raise ValueError("UUID")

    def rechercher(i):
        clause = ",".join("'" + k + "'" for k in uu[i : i + 15])
        res = appel(
            dict(
                where=f"contractfolderid in ({clause}) and dateparution<=date'{FIN}'",
                select="idweb,contractfolderid,dateparution,nature,etat",
                limit=100,
            )
        )
        if res["total_count"] != len(res["results"]):
            raise ValueError("Réponse tronquée")
        return {r["idweb"] for r in res["results"]}

    with ThreadPoolExecutor(4) as pool:
        trouves = set().union(*pool.map(rechercher, range(0, len(uu), 15)))
    if not {r["id"] for r in rows if r["procedure"]} <= trouves:
        raise ValueError("Index incomplet")
    extra = {k for r in rows for k in r["liens"].split()}
    collecter(
        rep, sorted(ids | extra | trouves | {r["id"] for r in lire("extension13.csv")})
    )
    return sorted((extra | trouves) - ids)


def classer(r):
    k = r["id"]
    t = normaliser(r["objet"])
    s = r["secteur"]
    if r["lecture"] == "écarté":
        return "écarté", r["motif"] or "exclusion antérieure"
    if s == "Recharge":
        if "rechargements en sable" in t:
            return "écarté", "rechargement sédimentaire"
        if "biognv" in t and "electri" not in t:
            return "écarté", "station de gaz"
        if re.search(
            "carburant|carte[s]? accreditiv|telepeage|peage|station[s]? service|badge",
            t,
        ):
            return "mixte", "énergie ou accès par carte, isoler la recharge"
        if re.search("fourniture d electricite|pdl bornes", t):
            return "connexe", "électricité achetée"
        if k in ("25-117064", "25-137918", "24-24665", "25-46089"):
            return "à préciser", "véhicule ou cycle, vérifier la prestation de recharge"
        if r["lecture"] == "complément":
            if k in (
                "24-78066",
                "24-96226",
                "24-131892",
                "25-63217",
                "25-89219",
                "26-42686",
            ):
                return "connexe", "étude, voirie ou maîtrise d’œuvre"
            if k in (
                "23-148060",
                "23-169623",
                "25-123524",
                "25-131148",
                "26-31623",
                "26-61174",
            ):
                return "mixte", "solaire, bâtiment ou station multi-énergie"
            if k in ("25-56421", "26-80462"):
                return "à préciser", "usage final à vérifier"
            return (
                "signal",
                "extension rétrospective, recharge mentionnée dans la prestation",
            )
    if s == "IA":
        if re.search(
            "stand du departement|exposition itinerante|organisation de sa journee", t
        ):
            return "connexe", "événement ou médiation"
        if k in ("23-173820", "23-179233", "24-31753", "26-39224", "26-86430"):
            return "connexe", "pilotage de projet, contenu technique à établir"
        if re.search(
            r"\b(formations?|acculturation|mooc|barometre|cartographie des usages|fresque)\b",
            t,
        ) and not re.search("acquisition|maintenance|installation", t):
            return "connexe", "formation ou analyse des usages"
        if "outil conversationnel" in t and "chatbot" in t:
            return "signal", "agent conversationnel, technologie non précisée"
    if r["lecture"] in ("indécis", "à arbitrer"):
        return "à préciser", "sigle ou périmètre à confirmer"
    if s == "Santé":
        if re.search(
            "ossature bois|batiment|extension (du service|bureaux|de l imagerie)|restructuration|construction|maitrise d (oeuvre|uvre)|travaux de|refection|amenagement de l ancien",
            t,
        ):
            if "installation d un irm" in t:
                return "mixte", "équipement et travaux"
            return "connexe", "immobilier, travaux ou maîtrise d’œuvre"
        if re.search(
            "sterile|films de radiologie|produits de contraste|usage unique|radiopharmaceutique|consommables",
            t,
        ):
            return "connexe", "consommables ou dispositifs associés"
        if "variante non obligatoire" in t:
            return "à préciser", "variante facultative"
    if s == "Géomatique" and re.search(
        "tamarin|aerosol|atmospher|profil[s]? de vent", t
    ):
        return (
            "connexe",
            "instrumentation scientifique, usage cartographique non établi",
        )
    if re.search(
        r"\b(amo|assistance a maitrise|maitrise d oeuvre|schema directeur|etude[s]? (sur|relative|portant)|diagnostics data)\b",
        t,
    ):
        return "connexe", "étude ou accompagnement"
    return "signal", "objet compatible, périmètre à confirmer au lot"


def charger(rep, ids):
    data = {}
    for k in ids:
        if not re.fullmatch(r"\d{2}-\d+", k):
            raise ValueError(k)
        b = (rep / (k + ".json")).read_bytes()
        d = json.loads(b)
        if d["idweb"] != k or d["dateparution"] > FIN or not d["donnees"]:
            raise ValueError(k)
        d["empreinte"] = sha256(b).hexdigest()
        data[k] = d
    return data


def verifier(data):
    rows = corpus()
    for r in rows:
        d = data[r["id"]]
        if (
            d["empreinte"] != r["empreinte_notice"]
            or d["dateparution"] != r["date"]
            or normaliser(d["objet"]) != normaliser(r["objet"])
            or normaliser(d["nomacheteur"] or "") != normaliser(r["acheteur"])
        ):
            raise ValueError(r["id"])
    return rows


def sorties(data):
    rows = verifier(data)
    uu = {r["procedure"] for r in rows if r["procedure"]}
    base = {r["id"] for r in rows}
    liens = {k for r in rows for k in r["liens"].split()}
    ext = {r["id"]: r for r in lire("extension13.csv")}
    if base & ext.keys() or not (liens | ext.keys()) <= data.keys():
        raise ValueError("Périmètre")
    ajout = []
    etude = []
    for k in sorted(data.keys() - base):
        a = data[k]
        u = (a["contractfolderid"] or "").lower()
        if k in liens or u in uu:
            ajout.append(
                dict(
                    id=k,
                    date=a["dateparution"],
                    procedure=u if u in uu else "",
                    renvoi="oui" if k in liens else "non",
                    nature=a["nature"],
                    etat=a["etat"],
                    acheteur=a["nomacheteur"],
                    objet=a["objet"],
                    empreinte=a["empreinte"],
                    source=a["url_avis"],
                )
            )
        if k in ext:
            if (a["objet"], a["dateparution"]) != (ext[k]["objet"], ext[k]["date"]):
                raise ValueError(k)
            rows.append(
                dict(
                    ext[k],
                    lecture="complément",
                    secteur="Recharge",
                    exercice=str(
                        int(ext[k]["date"][:4]) - (ext[k]["date"][5:7] < "10")
                    ),
                    stade=a["nature"],
                    groupe="",
                )
            )
    for r in rows:
        statut, motif = classer(r)
        etude.append(
            dict(
                id=r["id"],
                exercice=r["exercice"],
                secteur=r["secteur"],
                origine=r["lecture"],
                stade=r["stade"],
                groupe=r["groupe"],
                classe=statut,
                motif=motif,
                source=r["source"],
                empreinte=data[r["id"]]["empreinte"],
            )
        )
    return etude, ajout


if __name__ == "__main__":
    rep = Path(sys.argv[1])
    if "--collecter" in sys.argv:
        extra = collecter_suites(rep)
    else:
        extra = [r["id"] for r in lire("suites15.csv")]
    data = charger(
        rep, {r["id"] for r in corpus() + lire("extension13.csv")} | set(extra)
    )
    etude, ajout = sorties(data)
    ecrire("lecture15.csv", etude)
    ecrire("suites15.csv", ajout)
