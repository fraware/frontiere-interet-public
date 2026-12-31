"""Constituer les listes fixées dans demande/PLAN_10.md."""

import csv
import json
from hashlib import sha256
from datetime import date, timedelta
from pathlib import Path
from scripts.annee import BASE, DOSSIER, journee

GEL = "2026-12-28"


def rang(k):
    return sha256(("frontiere-10/" + k).encode()).hexdigest()


def lire(nom):
    with (DOSSIER / nom).open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def ecrire(nom, rows):
    with (DOSSIER / nom).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=list(rows[0]), delimiter=";", lineterminator="\n"
        )
        w.writeheader()
        w.writerows(rows)


def sondage():
    exclus = {r["id"] for r in lire("avis_annuels.csv")}
    pool = {}
    for i in range(365):
        rows, _ = journee(BASE, date(2025, 10, 1) + timedelta(days=i))
        for r in rows:
            if r["id"] not in exclus:
                pool[r["id"]] = r
    if len(pool) != 123406:
        raise ValueError("Périmètre modifié")
    return [
        dict(
            id=k,
            date=pool[k]["date_parution"],
            objet=" ".join((pool[k]["objet"] or "").split()),
            source=pool[k]["avis"],
        )
        for k in sorted(pool, key=rang)[:150]
    ]


def catalogue(p):
    data = p.read_bytes()
    if (
        sha256(data).hexdigest()
        != "df129b0a56a56ae4194a02fe0caf3cc732df320b461044e39bf09ecdc537dd22"
    ):
        raise ValueError("Version du catalogue différente")
    # Plusieurs champs textuels contiennent un saut de ligne littéral.
    rows = json.loads(data, strict=False)["data"]
    return sorted(rows, key=lambda r: rang(r["id"]))


def valide(d):
    try:
        return date.fromisoformat(d).isoformat() == d and d <= GEL
    except (ValueError, TypeError):
        return False


def selection(rows):
    cohorte, produits = [], []
    for r in rows:
        a = r["attributes"]
        phases = [
            p["start"]
            for p in a["phases"]
            if p["name"] == "construction" and valide(p["start"])
        ]
        lancements = [
            p["date"]
            for p in a["events"]
            if p["name"] == "product_launch" and valide(p["date"])
        ]
        if phases and "2022" <= min(phases)[:4] <= "2024" and len(cohorte) < 50:
            cohorte.append((r, min(phases)))
        if lancements and len(produits) < 100:
            produits.append((r, min(lancements)))
    return cohorte, produits


def dernier(phases, date_fin, debut="0001-01-01"):
    connus = [
        p for p in phases if debut <= p["start"] <= date_fin and valide(p["start"])
    ]
    if not connus:
        return "inconnu"
    date_max = max(p["start"] for p in connus)
    return " + ".join(sorted(set(p["name"] for p in connus if p["start"] == date_max)))


def produire_beta(path, dossier):
    from html import unescape

    rows = catalogue(path)
    cohorte, panel = selection(rows)
    initiaux = {r["id"] for r, d in panel}
    toutes = []
    suivis = []
    index = dict((r["id"], d) for r, d in cohorte)
    for r in rows:
        k = r["id"]
        a = r["attributes"]
        lancements = sorted(
            e["date"]
            for e in a["events"]
            if e["name"] == "product_launch" and valide(e["date"])
        )
        if not lancements and k not in index:
            continue
        page = (dossier / k).read_bytes()
        if a["name"].lower() not in unescape(page.decode()).lower():
            raise ValueError(k)
        phases = [p for p in a["phases"] if valide(p["start"])]
        statut = dernier(phases, GEL)
        base = dict(
            id=k,
            service=a["name"],
            incubateur=r["relationships"]["incubator"]["data"]["id"],
            fiche="https://beta.gouv.fr/startups/" + k + ".html",
            empreinte_fiche=sha256(page).hexdigest(),
            phases=" | ".join(
                p["start"] + " " + p["name"]
                for p in sorted(phases, key=lambda p: p["start"])
            ),
            dernier_jalon=statut,
            lancement=lancements[0] if lancements else "",
        )
        if k in index:
            origine = index[k]
            terme = str(date.fromisoformat(origine) + timedelta(days=365))
            suivants = [p for p in phases if origine < p["start"] <= terme]
            suivis.append(
                dict(
                    **base,
                    construction=origine,
                    jour365=terme,
                    nouveau_jalon=dernier(suivants, terme),
                    lancement_dans_annee=(
                        "oui"
                        if any(origine <= d <= terme for d in lancements)
                        else "non documenté"
                    )
                )
            )
        if lancements:
            repo = a.get("repository", "")
            indic = a.get("stats_url", "")
            abandon = any(
                p["name"].startswith("abandon") and p["start"] < lancements[0]
                for p in phases
            )
            construit = any(
                p["name"]
                in (
                    "construction",
                    "acceleration",
                    "consolidation",
                    "opere",
                    "transfere",
                )
                for p in phases
            )
            if abandon:
                qualification = "chronologie à vérifier"
            elif not construit:
                qualification = "lancement seul"
            else:
                qualification = "lancement et phase de réalisation"
            if qualification != "lancement et phase de réalisation":
                test = "Obtenir le livrable daté et clarifier la chronologie avant tout transfert."
            elif statut.startswith("abandon"):
                test = "Retrouver les archives, le droit de réemploi et un mainteneur avant reprise."
            elif statut == "transfere":
                test = "Identifier le repreneur et lui faire traiter une variante sans l’équipe initiale."
            elif repo:
                test = "Vérifier la licence et reconstruire une version figée sur données témoins."
            else:
                test = "Obtenir la procédure et faire reproduire un dossier par un autre service."
            toutes.append(
                dict(
                    **base,
                    serie="initiale" if k in initiaux else "extension",
                    niveau=qualification,
                    depot_declare=repo,
                    indicateurs_declares=indic,
                    epreuve=test,
                    disponibilite="inconnue"
                )
            )
    ecrire("lancements.csv", toutes)
    ecrire("cohorte.csv", suivis)


def borne(n_total, n, observes):
    """Inversion exacte du test unilatéral sous tirage uniforme sans remise."""
    from math import comb

    if not 0 <= observes <= n <= n_total or n == 0:
        raise ValueError("Effectif invalide")
    base = comb(n_total, n)
    lo, hi = 0, n_total
    while lo < hi:
        k = (lo + hi + 1) // 2
        masse = sum(comb(k, i) * comb(n_total - k, n - i) for i in range(observes + 1))
        if masse * 20 >= base:
            lo = k
        else:
            hi = k - 1
    return lo


def annoter(dossier):
    annexes = {
        23: "Fluides médicaux, entretien des installations",
        57: "Habillement et literie à usage unique",
        149: "Recharge des batteries décrite pour des véhicules, achat de bornes non établi",
        24: "Télégestion de postes de refoulement, relève de compteurs non établie",
    }
    out = []
    for i, r in enumerate(sondage(), 1):
        p = dossier / (r["id"] + ".pdf")
        out.append(
            dict(
                **r,
                lecture=(
                    "titre insuffisant" if i in (23, 57) else "hors cible explicite"
                ),
                precision=annexes.get(i, ""),
                pdf="https://www.boamp.fr/telechargements/FILES/PDF/"
                + r["date"][:7].replace("-", "/")
                + "/"
                + p.name,
                sha256=sha256(p.read_bytes()).hexdigest()
            )
        )
    ecrire("sondage.csv", out)


if __name__ == "__main__":
    import sys

    produire_beta(*map(Path, sys.argv[1:3]))
    annoter(Path(sys.argv[3]))
    print(borne(123406, 150, 0), borne(123406, 150, 2))
