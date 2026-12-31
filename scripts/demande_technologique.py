"""Observatoire BOAMP. Distinguer sélection lexicale, avis, procédures et résultats."""
import argparse
import csv
from collections import Counter
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
import re

from scripts.suivi_sepia import BASE, FIN, RACINE, journee, normaliser

DEBUT = date(2026, 8, 3)
DOSSIER = RACINE / "demande"
MOTIFS = {
    "IA": r"intelligence artificielle|machine learning|apprentissage automatique|\bia\b|\bi a\b|deep learning|apprentissage profond",
    "Santé": r"imagerie medicale|telemedecine",
    "Télérelève": r"telereleve|tele releve",
    "Recharge": r"bornes? de recharge|\birve\b|infrastructures? de recharge",
    "Géomatique": r"\blidar\b|photogrammetrie",
}


def reperer(base=BASE):
    retenus, vus = {}, set()
    for i in range((FIN - DEBUT).days + 1):
        lignes, _ = journee(base, DEBUT + timedelta(days=i))
        for r in lignes:
            k = r["id"]
            if k in vus:
                raise ValueError(f"Avis répété {k}")
            vus.add(k)
            objet = normaliser(r["objet"] or "")
            secteurs = [s for s, m in MOTIFS.items() if re.search(m, objet)]
            if secteurs:
                if len(secteurs) != 1:
                    raise ValueError(f"Arbitrage multisectoriel nécessaire {k}")
                retenus[k] = dict(r, secteur=secteurs[0])
    return len(vus), retenus


def lire(nom, champs):
    with (DOSSIER / nom).open(encoding="utf-8", newline="") as src:
        lecteur = csv.reader(src, delimiter=";", strict=True)
        if next(lecteur) != champs.split():
            raise ValueError(nom)
        for ligne in lecteur:
            if not all(v.strip() for v in ligne):
                raise ValueError(f"Champ vide dans {nom}")
            yield dict(zip(champs.split(), ligne, strict=True))


def construire(archives=None):
    total, candidats = reperer()
    avis = {}
    for r in lire("revue.csv", "id procedure stade lots motif sha256"):
        k = r["id"]
        if k not in candidats or k in avis or not re.fullmatch("[0-9a-f]{64}", r["sha256"]):
            raise ValueError(k)
        if archives is not None:
            contenu = (archives / (k + ".pdf")).read_bytes()
            if not contenu.startswith(b"%PDF-") or sha256(contenu).hexdigest() != r["sha256"]:
                raise ValueError(f"Version PDF différente {k}")
        if r["stade"] not in {"consultation", "correction", "résultat", "écarté", "incertain", "manifestation"}:
            raise ValueError(f"Stade inconnu {k}")
        if r["lots"] != "?" and not re.fullmatch("[1-9][0-9]*", r["lots"]):
            raise ValueError(f"Lots {k}")
        avis[k] = candidats[k] | r
    if avis.keys() != candidats.keys():
        raise ValueError("Revue incomplète")
    for k, x in avis.items():
        p = x["procedure"]
        if p not in avis or avis[p]["procedure"] != p or avis[p]["secteur"] != x["secteur"]:
            raise ValueError(f"Rattachement {k}")
        if (x["stade"] == "correction" and p == k) or (p != k and (
                avis[p]["stade"] != "consultation" or x["stade"] not in {"correction", "résultat"}
                or avis[p]["date_parution"] > x["date_parution"])):
            raise ValueError(f"Chronologie {k}")
    offres = {}
    for ligne in lire("resultats.csv", "avis lot attributaire nature euros repere"):
        k, lot = ligne["avis"], ligne["lot"]
        if avis[k]["stade"] != "résultat" or (k, lot) in offres:
            raise ValueError(f"Résultat {k} {lot}")
        if ligne["nature"] not in {"offre", "attribution_HT", "inconnu"} or (
                (ligne["nature"] == "inconnu") != (ligne["euros"] == "?")):
            raise ValueError(f"Nature {k}")
        if ligne["euros"] != "?" and not re.fullmatch(r"[0-9]+(\.[0-9]{1,2})?", ligne["euros"]):
            raise ValueError(f"Montant {k}")
        offres[k, lot] = ligne
    for k, r in avis.items():
        if r["stade"] == "résultat":
            attendu = int(r["lots"]) if r["lots"] != "?" else 1
            if sum(i == k for i, _ in offres) != attendu:
                raise ValueError(f"Couverture des résultats {k}")
    return total, avis, offres


def vue(data):
    total, avis, offres = data
    lignes = ["# Demande technologique publique", "",
              "Du 3 août au 1er octobre 2026 · [Périmètre et méthode](README.md) · "
              "[Lots et attributaires](resultats.csv) · [Contrôles des PDF](revue.csv)", "",
              f"{total} notices, {len(avis)} titres repérés. Les colonnes de stade comptent des avis. "
              "La dernière colonne regroupe les consultations, manifestations et résultats reliés. "
              "Les incertains et les exclusions en sont retirés.",
              "", "| Domaine | Consultations | Manifestations | Corrections | Résultats | Incertains | Écartés | Procédures repérées |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for secteur in [*MOTIFS, "Ensemble"]:
        x = [r for r in avis.values() if secteur in (r["secteur"], "Ensemble")]
        c = Counter(r["stade"] for r in x)
        nb = len({r["procedure"] for r in x if r["stade"] not in {"écarté", "incertain"}})
        valeurs = [c[k] for k in ("consultation", "manifestation", "correction", "résultat", "incertain", "écarté")]
        lignes.append(f"| {secteur} | " + " | ".join(map(str, valeurs + [nb])) + " |")
    for secteur in MOTIFS:
        lignes.extend(["", "## " + secteur])
        for k, r in sorted(avis.items()):
            if r["secteur"] != secteur:
                continue
            url = "https://www.boamp.fr/telechargements/FILES/PDF/" + r["date_parution"][:7].replace("-", "/") + "/" + k + ".pdf"
            lignes.extend(["", f"### {k} · {r['acheteur']} · {r['stade']}", "",
                           f"{r['date_parution']} · [Avis]({r['avis']}) · [PDF]({url}) · "
                           f"Groupe {r['procedure']} · Lots ou unité de réponse {r['lots']}", "",
                           r["objet"].strip(), "", r["motif"]])
            for (id_avis, lot), o in offres.items():
                if k == id_avis:
                    montant = "montant inconnu" if o["euros"] == "?" else o["nature"] + " " + o["euros"] + " €"
                    lignes.extend(["", f"- {lot} · {o['attributaire']} · {montant} · {o['repere']}"])
    return "\n".join(lignes) + "\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--verifier", action="store_true")
    p.add_argument("--pdf", type=Path)
    args = p.parse_args()
    rendu = vue(construire(args.pdf))
    if args.verifier:
        if rendu != (DOSSIER / "OBSERVATOIRE.md").read_text(encoding="utf-8"):
            p.error("Revoir les avis et mettre à jour le tableau")
    else:
        print(rendu, end="")
