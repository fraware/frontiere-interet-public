"""Contrôler l'identité des notices, conserver les incertitudes et dater les lots."""

import json, re, sys
from pathlib import Path
from hashlib import sha256
from datetime import date
from collections import defaultdict, Counter
from scripts.echantillons import lire, ecrire
from scripts.fenetres11 import ajouter
from scripts.suivi_sepia import normaliser
from scripts.annee import MOTIFS, VARIANTES
from scripts.collecte12 import URL

EXCLUS = {}
for motif, cles in {
    "Groupement ou référence de consultation": "23-137828 23-143893 24-46724 24-59139 24-61424 24-65676 24-67257 24-108845 24-122077 24-139490 25-9943 25-10504 25-11011 25-69323 25-70759 25-87356 25-97374",
    "Sigle institutionnel ou établissement": "23-137005 23-136528 23-155938 23-164949 23-165756 23-167739 23-180521 24-2951 24-47886 24-47888 24-56324 24-62045 24-64691 24-87601 24-93592 24-100376 24-116976 24-127971 24-133121 25-14692 25-39566 25-45329 25-76289 25-82604 25-95020",
    "Incendie ou habilitation": "23-138281 23-152477 23-159934 23-166907 24-12601 24-57902 24-62445 24-125963 25-77949 25-89439 25-99549",
    "Assurances IARD": "23-150582 24-35281",
    "Biologie, déchets de soins ou typage": "23-156934 25-95505 25-106879",
    "Typographie ou référence immobilière": "24-82734 24-116450 24-117358 24-142430 25-30066 25-54628 25-79424 25-105695",
    "Transport de matériel d’exposition": "24-100464 24-128577",
    "Référence de matériel": "23-162650",
}.items():
    for k in cles.split():
        EXCLUS[k] = motif
EXCLUS["25-45111"] = "Dénomination de l’organisme audité"
IA_TITRE = set(
    "23-168467 23-177866 24-10597 24-77173 24-144140 25-14513 25-18185 25-22284 25-24968 25-30219 25-33750 25-38640 25-48463 25-49467 25-86852".split()
)


def qualifier(t, d, s):
    if s == "IA":
        if re.search(
            "intelligence[s]? artificielle|machine learning|apprentissage automatique|apprentissage profond|deep learning|ia generative|agent[s]? conversationnel|chatbot|modele[s]? de langage",
            normaliser(t + " " + d),
        ):
            return "indice explicite"
        return "à arbitrer"
    return "indice lexical"


def liste(x):
    return x if isinstance(x, list) else [x] if x else []


def lots(r):
    ef = json.loads(r["donnees"]).get("EFORMS", {})
    for l in liste(ef.get("ContractNotice", {}).get("cac:ProcurementProjectLot")):
        projet = l.get("cac:ProcurementProject", {})
        for p in liste(projet.get("cac:PlannedPeriod")):
            start = p.get("cbc:StartDate", "")[:10]
            end = p.get("cbc:EndDate", "")[:10]
            m = p.get("cbc:DurationMeasure") or {}
            if not start or (
                not end
                and (
                    m.get("@unitCode") != "MONTH"
                    or not str(m.get("#text", "")).isdigit()
                )
            ):
                continue
            n = m.get("#text", "") if m.get("@unitCode") == "MONTH" else ""
            borne = (
                date.fromisoformat(end)
                if end
                else ajouter(date.fromisoformat(start), int(n))
            )
            if borne <= date.fromisoformat(start):
                continue
            yield dict(
                id=r["idweb"],
                lot=l["cbc:ID"]["#text"],
                debut_prevu=start,
                mois=n,
                borne=borne.isoformat(),
                calcul="fin publiée" if end else "début prévu + durée",
                renouvellement=(
                    "mention"
                    if "cac:Renewal" in str(projet.get("cac:ContractExtension"))
                    else "non repéré"
                ),
                revue_six_mois=ajouter(borne, -6).isoformat(),
            )


def construire(base, pdf):
    annuels = {r["id"]: r for r in lire("avis_annuels.csv")}
    raw = {}
    rows = []
    calendrier = []
    for y in range(2023, 2026):
        for a in lire(f"signaux{y}.csv"):
            k = a["id"]
            data = (base / (k + ".json")).read_bytes()
            r = json.loads(data)
            if (
                r["idweb"],
                r["dateparution"],
                normaliser(r["objet"]),
                normaliser(r["nomacheteur"] or ""),
            ) != (
                k,
                a["date"],
                normaliser(a["objet"]),
                normaliser(a["acheteur"]),
            ) or not r[
                "donnees"
            ]:
                raise ValueError(k)
            p = pdf / (k + ".pdf")
            h = ""
            if p.exists() and p.read_bytes().startswith(b"%PDF-"):
                txt = (pdf / (k + ".txt")).read_text()
                if not re.search(r"Annonce n°\s*" + k + r"\b", txt[:1100]):
                    raise ValueError(k)
                h = sha256(p.read_bytes()).hexdigest()
                if k in annuels and annuels[k]["sha256"] != h:
                    raise ValueError(k)
            stade = (
                "correction"
                if r["etat"] == "RECTIFICATIF"
                else {
                    "ATTRIBUTION": "résultat",
                    "APPEL_OFFRE": "consultation",
                    "ANNULATION": "annulation",
                }.get(r["nature"], "autre")
            )
            q = (
                annuels[k]["classement"]
                if k in annuels
                else (
                    "écarté"
                    if k in EXCLUS
                    else (
                        "IA précisée par l’objet"
                        if k in IA_TITRE
                        else qualifier(a["objet"], r["donnees"], a["secteur"])
                    )
                )
            )
            u = (r["contractfolderid"] or "").lower()
            if not re.fullmatch(r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}", u):
                u = ""
            row = dict(
                id=k,
                exercice=y,
                date=a["date"],
                secteur=a["secteur"],
                acheteur=a["acheteur"],
                objet=a["objet"],
                lecture=q,
                motif=EXCLUS.get(k, annuels.get(k, {}).get("motif", "")),
                stade=stade,
                procedure=u,
                liens=" ".join(r["annonce_lie"] or []),
                groupe=k,
                source=a["source"],
                empreinte_notice=sha256(data).hexdigest(),
                empreinte_pdf=h,
            )
            rows.append(row)
            raw[k] = row
            if stade == "consultation" and q not in ("écarté", "à arbitrer", "indécis"):
                calendrier.extend(lots(r))
    # Composantes documentaires, sans fusion par simple ressemblance de nom.
    parent = {k: k for k in raw}

    def racine(k):
        while k != parent[k]:
            k = parent[k]
        return k

    def unir(a, b):
        x, y = sorted((racine(a), racine(b)))
        parent[y] = x

    uuid = {}
    for k, r in raw.items():
        if r["procedure"]:
            unir(k, uuid.setdefault(r["procedure"], k))
        for z in r["liens"].split():
            if z in raw:
                unir(k, z)
    groupes = defaultdict(list)
    for r in rows:
        r["groupe"] = racine(r["id"])
        groupes[r["groupe"]].append(r)
    for y in range(2023, 2026):
        ecrire(f"notices{y}.csv", [r for r in rows if r["exercice"] == y])
    for x in calendrier:
        r = raw[x["id"]]
        g = groupes[r["groupe"]]
        x.update(
            acheteur=r["acheteur"],
            secteur=r["secteur"],
            groupe=r["groupe"],
            suites=" ".join(
                a["id"]
                for a in g
                if a["stade"] in ("résultat", "correction", "annulation")
            ),
            source=r["source"],
        )
    ecrire("calendrier.csv", sorted(calendrier, key=lambda x: x["borne"]))
    print(
        len(groupes),
        len(calendrier),
        Counter(r["lecture"] for r in rows),
        len(set(EXCLUS) - set(raw)),
    )
    for y in range(2023, 2026):
        a = [r for r in rows if r["exercice"] == y]
        print(
            y,
            Counter(r["stade"] for r in a),
            Counter(r["lecture"] for r in a),
            sum(bool(r["empreinte_pdf"]) for r in a),
        )


if __name__ == "__main__":
    construire(Path(sys.argv[1]), Path(sys.argv[2]))
