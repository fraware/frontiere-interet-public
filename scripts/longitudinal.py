"""Tester les rapprochements DECP. Une cooccurrence reste une piste à relire."""

import json, re, sys
from pathlib import Path
from hashlib import sha256
from scripts.echantillons import DOSSIER, ecrire, lire
from scripts.rapprocher_contrats import MOIS
from scripts.suivi_sepia import normaliser
from collections import defaultdict
from datetime import date

OBJET = re.compile(
    r"intelligence artificielle|tele ?releve|recharge.*vehicule|borne.*recharge|\birve\b|imagerie medicale|teleconsultation|photogrammetr|\blidar\b|telemedecine|drimbox|agentique|2026smnb211|2600018"
)
DOSSIERS = {
    ("25830274400044", "2025000000542T"),
    ("25830274400044", "2026000000612T"),
    ("22720002900014", "202626123"),
    ("51061105600233", "202423A02"),
    ("20003488200015", "202403/MOB"),
}


def pdfs(rep):
    import subprocess

    index = defaultdict(list)
    for a in lire("avis_annuels.csv"):
        if a["stade"] != "résultat" or not a["groupe"]:
            continue
        p = rep / (a["id"] + ".pdf")
        if sha256(p.read_bytes()).hexdigest() != a["sha256"]:
            raise ValueError(p)
        t = subprocess.check_output(["pdftotext", "-layout", str(p), "-"]).decode()
        ids = set(re.findall(r"\b\d{9}(?:\d{5})?\b", t))
        dates = set(
            re.findall(
                r"(?:Date de conclusion du marché|Date d.attribution)\s*:\s*(\d{2}/\d{2}/\d{2,4})",
                t,
            )
        )
        for s in ids:
            if len(s) == 14:
                index[s].append((a, {u[:9] for u in ids if u[:9] != s[:9]}, dates))
    return index


def fichier(rep):
    meta = json.loads((DOSSIER / "decp.json").read_text(encoding="utf-8"))
    for m in MOIS:
        data = (rep / f"decp-{m}.json").read_bytes()
        if sha256(data).hexdigest() != meta[m]["extrait"]["sha256"]:
            raise ValueError(m)
        for i, r in enumerate(json.loads(data)["marches"]["marche"], 1):
            yield m, i, r


def rapprocher(index, rows):
    liens = []
    suivi = []
    for m, i, r in rows:
        s = (r.get("acheteur") or {}).get("id")
        cle = s, r.get("id")
        if s not in index and cle not in DOSSIERS:
            continue
        objet = " ".join((r.get("objet") or "").split())
        if cle not in DOSSIERS and not OBJET.search(normaliser(objet)):
            continue
        ids = [t["titulaire"]["id"] for t in (r.get("titulaires") or [])]
        base = dict(
            mois=m,
            rang=i,
            acheteur=s,
            marche=r["id"],
            objet=objet,
            notification=r.get("dateNotification"),
            duree=r.get("dureeMois"),
            montant=r.get("montant"),
            titulaires=" ".join(ids),
        )
        if cle in DOSSIERS:
            mods = [v["modification"] for v in (r.get("modifications") or [])]
            suivi.append(
                dict(
                    **base,
                    nombre=len(mods),
                    modifications=" | ".join(
                        str(t.get("id"))
                        + " "
                        + str(t.get("dateNotificationModification"))
                        for t in mods
                    ),
                )
            )
        for a, sirens, dates in index.get(s, []):
            commun = sorted(set(x[:9] for x in ids) & sirens)
            if not commun:
                continue
            notification = date.fromisoformat(r["dateNotification"])
            commun_date = any(
                notification.strftime(fmt) in dates for fmt in ("%d/%m/%Y", "%d/%m/%y")
            )
            liens.append(
                dict(
                    avis=a["id"],
                    groupe=a["groupe"],
                    **base,
                    sirens_communs=" ".join(commun),
                    date_concordante="oui" if commun_date else "à contrôler",
                )
            )
    return liens, suivi


if __name__ == "__main__":
    liens, suivi = rapprocher(pdfs(Path(sys.argv[1])), fichier(Path(sys.argv[2])))
    ecrire("candidats_decp.csv", liens)
    ecrire("trajectoires.csv", suivi)
