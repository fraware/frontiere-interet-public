"""Rejouer les recherches ciblées dans les fichiers mensuels DECP figés."""
import argparse
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
import unicodedata

DOSSIER = Path(__file__).resolve().parents[1] / "demande"
MOIS = ["2024-12"] + [f"{a}-{m:02}" for a in (2025, 2026) for m in range(1, 13)]


def selection(r):
    """Sélection large. Une référence identique ne garantit pas la même procédure."""
    acheteur = str((r.get("acheteur") or {}).get("id"))
    texte = " ".join(str(r.get(k, "")) for k in ("id", "idAccordCadre", "objet"))
    brut = texte.lower()
    if not (acheteur.startswith(("510611056", "110002011")) or
            any(t in brut for t in ("0225", "sgdsn", "sepia", "sépia", "f0702", "smnb211", "r055",
                                     "agentique", "drimbox", "26wg052", "2026tic0013"))):
        return False
    cle = re.sub("[^a-z0-9]", "", unicodedata.normalize("NFKD", brut))
    return (any(t in cle for t in ("2023a0225", "sgdsnbam202612", "sepia", "2026f07024",
                                   "2026f07025", "2026smnb211", "2024r055001005",
                                   "2024r055002005", "iaagentique", "drimbox", "26wg052", "2026tic0013"))
            or (acheteur.startswith("510611056") and any(t in cle for t in ("telereleve", "connectivite")))
            or (acheteur.startswith("110002011") and any(t in cle for t in ("intelligenceartificielle",
                                                                          "modele", "evaluation"))))


def extraire(path, meta):
    """Un mois à la fois. Contrôler l’empreinte éditeur avant d’extraire les lignes."""
    data = path.read_bytes()
    if len(data) != meta["octets"] or sha1(data).hexdigest() != meta["sha1_catalogue"]:
        raise ValueError(f"Fichier différent du catalogue {path.name}")
    empreinte = sha256(data).hexdigest()
    rows = json.loads(data)["marches"]["marche"]
    del data
    res = []
    for i, r in enumerate(rows, 1):
        if selection(r):
            res.append({"rang": i, **{k: r.get(k) for k in (
                "id", "acheteur", "objet", "idAccordCadre", "dateNotification",
                "datePublicationDonnees", "dureeMois", "montant", "offresRecues", "titulaires", "source")}})
    return {"sha256": empreinte, "lignes": len(rows), "candidats": res}


def verifier(repertoire):
    manifeste = json.loads((DOSSIER / "decp.json").read_text(encoding="utf-8"))
    if sorted(manifeste) != MOIS:
        raise ValueError("Mois absents ou supplémentaires")
    for mois in MOIS:
        meta = manifeste[mois]
        if extraire(repertoire / f"decp-{mois}.json", meta) != meta["extrait"]:
            raise ValueError(f"Revoir les résultats du mois {mois}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("repertoire", type=Path)
    verifier(p.parse_args().repertoire)
