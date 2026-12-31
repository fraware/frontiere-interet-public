"""Comparer des opérations précises, à conditions administratives proches."""

from collections import defaultdict
from datetime import date
from fractions import Fraction
import re
import sys
from pathlib import Path
from scripts.paires_achats import candidats
from scripts.echantillons import lire, ecrire
from scripts.suivi_sepia import normaliser

# Chaque expression doit être satisfaite. Première classe correspondante.
CLASSES = {
    "copieurs en location": (
        "location|locatif",
        "copieur|multifonction",
        "maintenance|entretien",
    ),
    "consommables impression": ("cartouche|toner|consommables d impression",),
    "papier reprographie": ("papier", "reprographie|papier d impression|papier blanc"),
    "postes portables": (
        "ordinateur.*portable|pc portable",
        "achat|acquisition|fourniture",
    ),
    "postes fixes": ("ordinateur.*bureau|poste.*fixe", "achat|acquisition|fourniture"),
    "renouvellement Microsoft": ("microsoft", "licence|abonnement"),
    "conseils en achat": (
        "assistance a maitrise|assistance a la maitrise",
        "passation|renouvellement",
        "marche",
    ),
    "gestion de bibliothèque": ("bibliotheque|mediatheque|sigb", "gestion|sigb"),
    "maintenance de paie": (
        r"\bpaie\b|\bpaye\b|sirh|ressources humaines",
        "maintenance|assistance",
    ),
    "maintenance financière": ("financ|comptab", "maintenance"),
    "maintenance état civil": ("etat civil", "maintenance"),
    "maintenance scolaire": ("enfance|periscolaire|affaires scolaires", "maintenance"),
    "maintenance élections": ("election|electoral", "maintenance"),
    "maintenance patrimoine": ("patrimoine|services techniques", "maintenance"),
    "maintenance hospitalière": ("dossier patient|dossier medical", "maintenance"),
    "maintenance de parapheur": ("parapheur", "maintenance"),
    "maintenance de vidéoprotection": (
        "videoprotection|videosurveillance",
        "maintenance",
    ),
    "maintenance de téléphonie": ("telephoni", "maintenance"),
    "maintenance délibérations": ("deliberation|gestion des assemblees", "maintenance"),
    "hébergement de sites": ("hebergement", "site.*internet|site.*web"),
    "archives électroniques": ("archivage electronique|archivage numerique",),
    "gestion de temps": ("gestion des temps|gestion du temps", "maintenance"),
    "refonte de site": ("refonte|creation", "site.*internet|site.*web"),
    "collecte déchets": ("collecte.*dechets|dechets.*collecte", "logiciel|maintenance"),
    "reprographie multifonction": (
        "acquisition|achat",
        "multifonction|photocopieur",
        "maintenance",
    ),
    "vote électronique": ("vote electronique",),
    "accueil petite enfance": ("petite enfance", "gestion"),
    "licences Adobe": ("adobe", "licence|abonnement"),
    "signature électronique": ("signature electronique", "certificat"),
}


def retenir(rows, interdits=None):
    exclus = {r["siret"][:9] for r in lire("paires.csv")}
    if interdits:
        exclus.update(interdits)
    limite = 5 if interdits else 20
    groupes = defaultdict(list)
    for k, r in rows.items():
        s = r["acheteur"]["id"][:9]
        if s in exclus:
            continue
        txt = normaliser(r.get("objet") or "")
        for nom, motifs in CLASSES.items():
            if interdits and nom in {
                "copieurs en location",
                "papier reprographie",
                "consommables impression",
                "reprographie multifonction",
            }:
                continue
            if all(re.search(m, txt) for m in motifs):
                groupes[nom, r["procedure"], r["nature"], r["dureeMois"]].append(
                    (k, s, txt)
                )
                break
    choix = defaultdict(list)
    for (nom, *_), g in groupes.items():
        for i, (k, s, t) in enumerate(g):
            a = rows[k]
            for j, z, u in g[:i]:
                if s == z or t == u:
                    continue
                b = rows[j]
                jours = abs(
                    (
                        date.fromisoformat(a["dateNotification"])
                        - date.fromisoformat(b["dateNotification"])
                    ).days
                )
                x, y = sorted((a["montant"], b["montant"]))
                if jours <= 180 and y <= 2 * x:
                    choix[nom].append(
                        (
                            a["codeCPV"] != b["codeCPV"],
                            Fraction(y) / Fraction(x),
                            jours,
                            j,
                            k,
                        )
                    )
    retenus = []
    while len(retenus) < limite:
        n = len(retenus)
        for nom in sorted(choix):
            for _, _, jours, j, k in sorted(choix[nom]):
                ids = {rows[m]["acheteur"]["id"][:9] for m in (j, k)}
                if ids.isdisjoint(exclus):
                    retenus.append((nom, jours, j, k))
                    exclus.update(ids)
                    break
            if len(retenus) == limite:
                break
        if n == len(retenus):
            break
    return retenus


def produire(rows, interdits=None):
    resultat = []
    for i, (nom, jours, j, k) in enumerate(
        retenir(rows, interdits), 16 if interdits else 1
    ):
        for pos in (j, k):
            r = rows[pos]
            titulaires = " ".join(t["titulaire"]["id"] for t in r["titulaires"])
            resultat.append(
                dict(
                    paire=i,
                    serie="complément" if interdits else "initiale",
                    fonction=nom,
                    ecart_jours=jours,
                    mois=pos[0],
                    rang=pos[1],
                    siret=r["acheteur"]["id"],
                    marche=r["id"],
                    objet=" ".join(r["objet"].split()),
                    cpv=r["codeCPV"],
                    nature=r["nature"],
                    procedure=r["procedure"],
                    duree=r["dureeMois"],
                    montant=r["montant"],
                    offres=r.get("offresRecues"),
                    titulaires=titulaires,
                )
            )
    return resultat


if __name__ == "__main__":
    racine = Path(sys.argv[1])
    initial = produire(dict(candidats(racine)))
    if len(initial) != 30:
        raise ValueError("Revoir la première sélection")
    suite = produire(
        dict(candidats(racine, avec_cle=True)), {r["siret"][:9] for r in initial}
    )
    ecrire("fonctions.csv", initial + suite)
