"""Comparer des flux par voie et contrôler les références du fichier des offres."""

import json, csv, hashlib, sys
from pathlib import Path
from collections import defaultdict
from scripts.echantillons import ecrire, lire, DOSSIER
from scripts.sondes30 import vague


def flux():
    t = lire("nominations29.csv")
    for an, refs in enumerate(
        [
            ("046542176", "046527464", "046527462"),
            ("048453006", "CI2024", "048424548"),
            ("CE2025", "050613287", "050613292"),
        ],
        2023,
    ):
        session = [x for x in t if x["effet"] == f"{an+1}-07-01"]
        (source,) = {x["source"] for x in session}
        for voie, n, ref in zip(
            ("externe", "interne", "examen professionnel"),
            (1 if an == 2025 else 2, 1, 1),
            refs,
            strict=True,
        ):
            url = (
                "https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000" + ref
                if ref.isdigit()
                else f"https://www.economie.gouv.fr/files/files/directions_services/cge/note-presentation-{ref}.pdf"
            )
            m = sum(x["voie"] == voie for x in session)
            yield dict(
                session=an,
                voie=voie,
                ouverts=n,
                nommes_an_suivant=m,
                ecart=n - m,
                affectation="inconnue",
                ouverture=url,
                decret=source,
            )


def offres(p):
    meta = json.loads((DOSSIER / "observations30/offres.json").read_text())
    with p.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != meta["sha256"]:
            raise ValueError(p)
    t = lire("emplois28.csv")
    cles = {x[k] for x in t for k in ("initial", "suite")}
    obs = defaultdict(list)
    with p.open(encoding="utf-8-sig", newline="") as f:
        for i, x in enumerate(csv.DictReader(f, delimiter=";"), 1):
            if x["Référence"] in cles:
                obs[x["Référence"]].append(x["Statut du poste"])
    if i != meta["lignes_lues"]:
        raise ValueError(i)
    for k in sorted(cles):
        yield dict(
            reference=k,
            lignes=len(obs[k]),
            statut_declare=" | ".join(sorted(set(obs[k]))),
            nomination_identifiable="non",
            source=meta["source"],
        )


def sondes():
    def charger(n):
        return json.loads((DOSSIER / f"observations30/{n}.json").read_bytes())

    d = charger("distant")
    for essai in ("distant", "local1", "local2"):
        for r in vague(d if essai == "distant" else d | {"local": charger(essai)}):
            yield dict(controle=essai, **r)


if __name__ == "__main__":
    ecrire("flux30.csv", list(flux()))
    ecrire("sondes30.csv", list(sondes()))
    ecrire("offres30.csv", list(offres(Path(sys.argv[1]))))
