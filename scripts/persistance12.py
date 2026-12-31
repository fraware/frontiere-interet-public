"""Étude complémentaire, indépendante des prédictions H1 et H2. Fichiers locaux."""

from datetime import date
from collections import Counter
import sys, json
from scripts.fenetres11 import ajouter
from scripts.terrain11 import charger, comparer, lecture

HORIZONS = (3, 6, 12, 24)


def suivi(entrees, observations, gel):
    """Mesure ponctuelle, par cohorte inscrite. Une absence n'est jamais un échec."""
    cohort = {}
    for r in entrees:
        k = r["episode"]
        if (
            not k
            or k in cohort
            or not all(
                r[x].strip()
                for x in (
                    "tache",
                    "piece_origine",
                    "temoin",
                    "lot_origine",
                    "protocole",
                    "agent",
                )
            )
            or r["accord"] != "oui"
            or r["agent"] == r["temoin"]
            or any(t["piece_origine"] == r["piece_origine"] for t in cohort.values())
            or r["autonomie_acceptee"] != "oui"
        ):
            raise ValueError("Origine non établie")
        if date.fromisoformat(r["origine"]) > gel:
            raise ValueError("Origine future")
        cohort[k] = r
    vus = set()
    pieces = {r["piece_origine"] for r in entrees}
    lots = {(k, r["lot_origine"]) for k, r in cohort.items()}
    bilans = {n: Counter() for n in HORIZONS}
    for r in observations:
        k = r["episode"]
        n = int(r["mois"])
        if k not in cohort or n not in HORIZONS or (k, n) in vus:
            raise ValueError("Observation orpheline ou répétée")
        vus.add((k, n))
        base = cohort[k]
        but = ajouter(date.fromisoformat(base["origine"]), n)
        d = date.fromisoformat(r["date"])
        if d > gel or not but <= d < ajouter(but, 1):
            raise ValueError("Hors fenêtre")
        if r["protocole"] != base["protocole"]:
            raise ValueError("Protocole modifié")
        if r["issue"] in ("absence occasion", "perte de suivi", "non comparable"):
            if not r["motif"].strip():
                raise ValueError("Absence à expliquer")
            bilans[n][r["issue"]] += 1
            continue
        if (
            r["issue"] != "mesurée"
            or not all(r[x].strip() for x in ("agent", "piece", "temoin", "lot"))
            or r["agent"] == r["temoin"]
            or r["piece"] in pieces
            or (k, r["lot"]) in lots
        ):
            raise ValueError("Preuve insuffisante ou réutilisée")
        pieces.add(r["piece"])
        lots.add((k, r["lot"]))
        codes = [r[x] for x in ("sortie_acceptee", "seuils_tenus", "sans_appui")]
        if not set(codes) <= {"oui", "non"}:
            raise ValueError("Critère manquant")
        if "non" in codes:
            bilans[n]["échec"] += 1
        else:
            bilans[n][
                (
                    "succès avec relève"
                    if base["agent"] != r["agent"]
                    else "succès même agent"
                )
            ] += 1
    for k, r in cohort.items():
        for n in HORIZONS:
            if (k, n) in vus:
                continue
            j = ajouter(date.fromisoformat(r["origine"]), n)
            bilans[n][
                (
                    "future"
                    if j > gel
                    else "ouverte" if gel < ajouter(j, 1) else "manquante"
                )
            ] += 1
    for n, b in bilans.items():
        ok = b["succès avec relève"] + b["succès même agent"]
        nb = ok + b["échec"]
        b["effectif"] = len(cohort)
        b["mesurées"] = nb
        b["part_parmi_mesurées"] = ok / nb if nb else None
    return bilans


def arbitrer(a, b, decisions):
    """Les deux originaux restent inchangés. Chaque divergence exige sa pièce."""
    bilan = comparer(a, b)
    x, y = lecture(a), lecture(b)
    attente = set(bilan["a_arbitrer"])
    for r in decisions:
        k = r["id"]
        if k not in attente or not all(
            r[f].strip() for f in ("piece", "motif", "arbitre")
        ):
            raise ValueError("Arbitrage injustifié")
        if r["decision"] not in {
            x[k],
            y[k],
            "indéterminé",
            "IA",
            "Santé",
            "Géomatique",
            "Recharge",
            "Télérelève",
            "hors périmètre",
        }:
            raise ValueError(k)
        attente.remove(k)
        x[k] = r["decision"]
    bilan["restants"] = len(attente)
    bilan["distribution_finale"] = dict(Counter(x.values())) if not attente else None
    return bilan


if __name__ == "__main__":
    if len(sys.argv) != 5 or sys.argv[1] not in ("suivi", "avis"):
        raise SystemExit(
            "suivi cohorte.csv observations.csv AAAA-MM-JJ ou avis A.csv B.csv arbitrages.csv"
        )
    a, b = map(charger, sys.argv[2:4])
    print(
        json.dumps(
            (
                suivi(a, b, date.fromisoformat(sys.argv[4]))
                if sys.argv[1] == "suivi"
                else arbitrer(a, b, charger(sys.argv[4]))
            ),
            ensure_ascii=False,
        )
    )
