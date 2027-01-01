"""Recalcul des écarts en centimes et index non nominatif des nominations."""

import json, sys
from pathlib import Path
from scripts.echantillons import ecrire, lire


def contrats(f):
    retenus = {x["marche"] for x in lire("notifications28.csv")} | {"2026F00033"}
    for l in f:
        edition, rang, ligne = l.split(" ", 2)
        x = json.loads(ligne)
        if str(x["id"]) not in retenus:
            continue
        ident = str((x.get("acheteur") or {}).get("id") or x.get("acheteur.id"))
        (t,) = x["titulaires"]
        yield dict(
            edition=edition,
            rang=rang,
            marche=x["id"],
            acheteur=ident,
            objet=x["objet"].strip(),
            date=x["dateNotification"],
            mois=int(float(x["dureeMois"])),
            montant=x["montant"],
            titulaire=t.get("titulaire", t)["id"],
            modifications=(
                len(x["modifications"]) if "modifications" in x else "non renseigné"
            ),
        )


def comptes():
    for nom, initial, lignes, acte, total, sha, lien in [
        (
            "Pernes-les-Fontaines",
            754122,
            [188300, -25520, -60000, -58880],
            52530,
            806652,
            "24276cb4cfc35fb19b409fc0b5913dba746128e8286b4af7053c903ac41ebcab",
            "e618660a0c4e2dc77e8de05191ab4049",
        ),
        (
            "Cournonterral",
            958872781,
            [67318668, -30938609, -18982064],
            17397995,
            976270776,
            "8f27efa4c80208ad7f9bdbf1c0cde94055b9baba9242cc98584cd11a74b5a3c0",
            "127895542c4007641fe485dbd88d62eb",
        ),
    ]:
        if initial + acte != total:
            raise ValueError(nom)
        yield dict(
            commune=nom,
            initial=initial,
            variations=json.dumps(lignes),
            somme=sum(lignes),
            avenant=acte,
            ecart=acte - sum(lignes),
            total=total,
            sha256=sha,
            document="https://api-politique.pappers.fr/territoire/document/"
            + lien
            + "/pdf",
        )


def repas():
    for niveau, totaux, services in [
        ("maternelle", [1002, 1064, 1246, 1196], [521, 661, 854, 681]),
        ("élémentaire", [809, 802, 740, 823], [328, 399, 349, 308]),
    ]:
        for i, v in enumerate(totaux):
            a, p, s, e = (
                [38, 19, 12, 31][i],
                [429, 364, 360, 467][i],
                services[i],
                [15, 19, 20, 17][i],
            )
            yield dict(
                niveau=niveau,
                annee=i + 2021,
                administration=a,
                production=p,
                service=s,
                entretien=e,
                total=v,
                ecart_arrondi=v - a - p - s - e,
                **{
                    "ecart_page_" + x["page"]: v - int(x["publie_centimes"])
                    for x in lire("cantines28.csv")
                },
            )


def nominations():
    for an, jour, ref, effectifs in [
        (2024, 9, "000049926872", [14, 2, 1, 0]),
        (2025, 8, "000051879582", [16, 2, 1, 1]),
        (2026, 24, "000054487025", [16, 1, 1, 1]),
    ]:
        for voie, n in zip(
            ["élève", "externe", "interne", "examen professionnel"],
            effectifs,
            strict=True,
        ):
            for i in range(1, n + 1):
                yield dict(
                    effet=f"{an}-07-01",
                    decret=f"{an}-07-{jour:02d}",
                    voie=voie,
                    rang_dans_la_liste=i,
                    source="https://www.legifrance.gouv.fr/jorf/id/JORFTEXT" + ref,
                )


if __name__ == "__main__":
    with Path(sys.argv[1]).open() as f:
        ecrire("marches29.csv", list(contrats(f)))
    for k, g in [("actes", comptes), ("repas", repas), ("nominations", nominations)]:
        ecrire(k + "29.csv", list(g()))
