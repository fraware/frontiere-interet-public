"""Fenêtre annuelle et contrôle secondaire par variantes lexicales."""

import csv
import subprocess
import re
from collections import Counter
from datetime import date, timedelta
from scripts.demande_technologique import BASE, DOSSIER, MOTIFS, journee, normaliser

VARIANTES = {
    "IA": r"\b(chatbot|ia[g]|llms?|gpt|ia generative|agents? conversationnels?|grands? modeles? de langage)\b|intelligences artificielles",
    "Santé": r"teleconsultation|teleexpertise|teleradiologie|imageries medicales|tele medecine",
    "Télérelève": r"releve a distance|telecomptage|radio ?releve|telerelecture",
    "Recharge": r"recharge (de |des |pour |pour les |pour des )?vehicules|stations? de recharge|points? de recharge",
    "Géomatique": r"lasergrammetrie|photogrammetriqu|nuages? de points|lidars",
}


def parcourir():
    vus, compte, lignes = set(), Counter(), []
    filtres = [
        (n, s, re.compile(m))
        for n, d in (("initial", MOTIFS), ("extension", VARIANTES))
        for s, m in d.items()
    ]
    for i in range(365):
        j = date(2025, 10, 1) + timedelta(days=i)
        avis, _ = journee(BASE, j)
        compte[str(j)[:7]] += len(avis)
        for r in avis:
            if r["id"] in vus:
                raise ValueError(r["id"])
            vus.add(r["id"])
            objet = normaliser(r["objet"] or "")
            for n, s, m in filtres:
                if m.search(objet):
                    lignes.append(dict(r, filtre=n, secteur=s))
                    break
    return compte, lignes


# Arbitrages portant sur l'objet du signal, tous secteurs confondus.
ERREURS = {
    "25-113714": "IA désigne le site de restauration",
    "26-3330": "typage HLA de classe I",
    "26-14581": "bâtiment I à Rodez",
    "26-85931": "bâtiment I à Rodez",
    "26-2347": "stand SIA",
    "26-69263": "assurance IARD",
    **dict.fromkeys(
        "25-126947 25-131017 26-21395 26-21534 26-54464 26-62378 26-86367".split(),
        "robinets incendie",
    ),
    **dict.fromkeys(
        "25-130731 25-131555 25-143341 26-15831 26-35959 26-83175".split(),
        "sigle institutionnel ponctué",
    ),
    **dict.fromkeys(
        "25-120349 25-130354 26-3988 26-4814 26-44458 26-58885".split(),
        "groupement abrégé GPT",
    ),
}
DOUTES = {"26-74041", "26-87600", "26-47639", "26-93424"}


def lecture(t, r, nationaux):
    """Séparer références d'avis, identifiant européen et texte des résultats."""
    k = r["id"]
    if not re.search(r"Annonce n°\s*" + k + r"\b", t[:1000]):
        raise ValueError(k)
    entete = t.strip().splitlines()[0]
    if "rectificatif" in entete or "Section 10 - Modification" in t:
        stade = "correction"
    elif "résultat" in entete or "attribution" in entete:
        stade = "résultat"
    elif "manifestation" in r["objet"].lower() or entete == "Qualification":
        stade = "signal"
    elif entete.startswith("Avis de marché"):
        stade = "consultation"
    else:
        raise ValueError(entete)
    uuid = re.search(r"Identifiant de la procédure\s*:\s*([0-9a-f-]{36})", t, re.I)
    refs = re.findall(r"Annonce n°\s*(\d{2}-\d+)", t)
    initial = next((v for v in refs if v != k), "")
    if k == "25-136625":
        initial = "24-71929"
    resultat = nationaux.get(k, "")
    if stade == "résultat" and not resultat and k not in ERREURS:
        # Conserver les rôles et les lots, y compris les groupes et issues mixtes.
        texte = " ".join(re.sub(r"(?m)^\s*\d+/\d+\s*$", " ", t).split())
        blocs = re.split(r"6\.1 Résultat . Identifiants? des lots?\s*:\s*", texte)[1:]
        extraits = []
        for bloc in blocs:
            lot = bloc.split()[0]
            lus = re.findall(r"Lauréat : (.*?) Offre :", bloc)
            if "Aucun lauréat" in bloc and not lus:
                lus = ["Aucun lauréat"]
            if not lus or any(len(v) > 400 for v in lus):
                raise ValueError(k)
            extraits.append(lot + " " + " / ".join(lus))
        resultat = " | ".join(extraits)
        if not resultat:
            raise ValueError(k)
    maxima = sorted(
        set(re.findall(r"Nombre maximal de renouvellements\s*:\s*(\d+)", t))
    )
    return dict(
        id=k,
        date=r["date_parution"],
        secteur=r["secteur"],
        filtre=r["filtre"],
        objet=" ".join(r["objet"].split()),
        acheteur=" ".join((r["acheteur"] or "").split()),
        classement="écarté" if k in ERREURS else "indécis" if k in DOUTES else "retenu",
        motif=ERREURS.get(k, "IA à confirmer" if k in DOUTES else ""),
        stade=stade,
        uuid=uuid[1].lower() if uuid else "",
        initial=initial,
        resultat=resultat,
        maxima_renouvellements=" / ".join(maxima),
        reconduction_mentionnee="oui" if "reconduct" in t.lower() else "non repérée",
    )


def extraire(pdf, lignes):
    from hashlib import sha256
    from concurrent.futures import ThreadPoolExecutor

    with (DOSSIER / "lectures_annuelles.csv").open(encoding="utf-8") as f:
        nationaux = dict(list(csv.reader(f, delimiter=";"))[1:])

    def extraire_un(r):
        p = pdf / (r["id"] + ".pdf")
        texte = subprocess.check_output(["pdftotext", "-layout", str(p), "-"]).decode()
        ligne = lecture(texte, r, nationaux)
        ligne["pdf"] = (
            "https://www.boamp.fr/telechargements/FILES/PDF/"
            + ligne["date"][:7].replace("-", "/")
            + "/"
            + p.name
        )
        ligne["sha256"] = sha256(p.read_bytes()).hexdigest()
        return ligne

    with ThreadPoolExecutor(max_workers=4) as pool:
        yield from pool.map(extraire_un, lignes)


def regrouper(avis):
    """Fermeture transitive par renvoi BOAMP ou identifiant de procédure commun."""
    parents = {}

    def racine(k):
        while parents.setdefault(k, k) != k:
            k = parents[k]
        return k

    for r in avis:
        for v in (r["uuid"], r["initial"]):
            if v:
                parents[racine(v)] = racine(r["id"])
    groupes = {}
    for r in avis:
        if r["classement"] == "retenu":
            groupes.setdefault(racine(r["id"]), []).append(r)
    for groupe in groupes.values():
        debut = [r for r in groupe if r["stade"] == "consultation"]
        k = (debut or groupe)[0]["id"]
        suites = [r["id"] for r in groupe if r["stade"] == "résultat"]
        for r in groupe:
            r["groupe"] = k
            r["avis_resultats"] = " ".join(suites)
    return list(groupes.values())


def construire(pdf):
    compte, lignes = parcourir()
    avis = list(extraire(pdf, lignes))
    groupes = regrouper(avis)
    colonnes = list(avis[0])
    for c in ("groupe", "avis_resultats"):
        if c not in colonnes:
            colonnes.append(c)
    import io

    flux = io.StringIO()
    w = csv.DictWriter(flux, fieldnames=colonnes, delimiter=";", lineterminator="\n")
    w.writeheader()
    w.writerows(avis)
    return flux.getvalue(), compte, groupes


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--verifier", action="store_true")
    args = p.parse_args()
    contenu, compte, groupes = construire(args.pdf)
    cible = DOSSIER / "avis_annuels.csv"
    if args.verifier:
        if cible.read_text(encoding="utf-8") != contenu:
            raise SystemExit("Extraction annuelle divergente")
    else:
        cible.write_text(contenu, encoding="utf-8")
    print(compte, sum(compte.values()), len(groupes))
