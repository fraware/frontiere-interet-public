"""Relecture par organisme contractant. Aucun établissement signataire imputé."""

from scripts.acheteurs21 import noms, valide, normaliser, lire, ecrire
from pathlib import Path
import sys, hashlib, subprocess, json
from scripts.collecte12 import collecter

AJOUTS = {
    "grenoble alpes metropole": "200040715",
    "metz metropole": "200039865",
    "communaute d agglomeration de marne et gondoire": "247700594",
    "camg": "247700594",
    "neoma reims": "834295354",
}
AJOUTS.update(
    {
        "sde 24": "252401476",
        "sdeer 17": "251702197",
        "sehv 87": "258708585",
        "sdec 23": "252309646",
        "fdee 19": "200087955",
        "avergies": "851396143",
        "gironde energies": "878594076",
        "ccas de mont saint aignan": "267600104",
        "regie de l eau metz metropole": "834329328",
        "centre hospitalier intercommunal des vallees de l ariege chiva": "260900238",
        "centre hospitalier saint louis": "260900014",
        "commune de la rochelle": "211703004",
    }
)


def controle(p):
    a = lire("acheteurs21.csv")
    s = {x["nom"]: x for x in lire("sources_acheteurs21.csv")}
    collecter(p / "bo", sorted({x["avis"] for x in a}))
    z = []
    refs = {}
    for i, x in enumerate(a, 1):
        b = (p / "bo" / (x["avis"] + ".json")).read_bytes()
        assert hashlib.sha256(b).hexdigest() == x["sha256"]
        parties = list(noms(json.loads(b)))
        assert " | ".join(k[0] for k in parties) == x["nom"]
        for n, cp, ville, brut in parties:
            ajout = AJOUTS.get(normaliser(n), "") if not x["siren_propose"] else ""
            candidats = ajout or s[n]["candidats"]
            for k in candidats.split(" | "):
                lieu = etat = ""
                if k:
                    f = p / k
                    u = (
                        "https://recherche-entreprises.api.gouv.fr/search?q="
                        + k
                        + "&per_page=10"
                    )
                    if not f.exists():
                        subprocess.run(
                            [
                                "curl",
                                "-fsSL",
                                "--retry",
                                "2",
                                "--max-time",
                                "35",
                                u,
                                "-o",
                                str(f),
                            ],
                            check=True,
                        )
                    (y,) = [
                        j
                        for j in json.loads(f.read_bytes())["results"]
                        if j["siren"] == k
                    ]
                    assert valide(k)
                    siege = y["siege"]
                    den = y["nom_raison_sociale"]
                    refs[k] = dict(
                        siren=k,
                        nom=den,
                        creation=y["date_creation"],
                        fermeture=y.get("date_fermeture") or "",
                        etat=y["etat_administratif"],
                        commune=siege["libelle_commune"],
                        cp=siege["code_postal"],
                        url=u,
                        sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                    )
                    if x["siren_propose"]:
                        assert k == x["siren_propose"] and den == s[n]["denomination"]
                    lieu = (
                        "commune"
                        if ville
                        and normaliser(ville)
                        == normaliser(siege["libelle_commune"] or "")
                        else (
                            "code postal"
                            if cp and cp == siege["code_postal"]
                            else "écart ou manque"
                        )
                    )
                    etat = (
                        "unité active"
                        if y["etat_administratif"] == "A"
                        and y["date_creation"]
                        and y["date_creation"] <= json.loads(b)["dateparution"]
                        else "chronologie à revoir"
                    )
                    if (
                        k == "252401476"
                        and y["date_creation"]
                        <= json.loads(b)["dateparution"]
                        < y["date_fermeture"]
                    ):
                        etat = "active à la publication, fermée depuis"
                z.append(
                    dict(
                        ligne=i,
                        avis=x["avis"],
                        organisme=n,
                        ville=ville,
                        cp=cp,
                        origine="complément" if ajout else "cycle 21",
                        siren=k,
                        controle=etat,
                        siege=lieu,
                    )
                )
    ecrire("unites22.csv", [refs[k] for k in sorted(refs)])
    ecrire("organismes22.csv", z)


if __name__ == "__main__":
    controle(Path(sys.argv[1]))
