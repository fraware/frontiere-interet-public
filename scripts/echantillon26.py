"""Une paire par origine, tirage déterministe après filtrage, sans sélection sur le verdict."""

from scripts.echantillons import ecrire
import csv, json, sys
from pathlib import Path
from scripts.fonctions26 import normaliser, acheteur
from scripts.collecte12 import collecter
import hashlib


def selection(t):
    t = list(t)
    for bas, haut, n in [(0.85, 1.01, 20), (0.65, 0.75, 10)]:
        u = [
            x for x in t if bas <= float(x["score"]) < haut and not int(x["identique"])
        ]
        u.sort(
            key=lambda x: hashlib.sha256(
                (x["origine"] + ":" + x["retour"]).encode()
            ).digest()
        )
        vus = set()
        for x in u:
            if x["origine"] in vus:
                continue
            yield x
            vus.add(x["origine"])
            if len(vus) == n:
                break


MOTIFS = [
    "programme annuel USESA, première partie",
    "Centre Morbihan, fourniture et pose",
    "extension en Thiérache",
    "programme annuel USESA, seconde partie",
    "rénovation plus ciblée",
    "Grande Rue et rue de l’Étang",
    "SVL, travaux annuels",
    "Canet, assainissement",
    "Bonnetan, maîtrise d’œuvre",
    "réactivation du charbon non reprise",
    "canalisations, programme annuel",
    "5 puis 14 communes",
    "assainissement collectif précisé",
    "Paris, deux lots",
    "illuminations de pont ajoutées",
    "branchements à distinguer",
    "études de réseau",
    "Morbihan, nouveau programme",
    "station de L’Isle-Jourdain",
    "Redon",
    "Ploemeur / Larmor",
    "Blavet / Redon",
    "Puilboreau / Moragne",
    "Oust / Arc Sud",
    "Chermignac / St Crépin",
    "Bussac / Brives",
    "Léoville / Corignac",
    "Aff / Belle Île",
    "Carnac / Houat",
    "Questembert / Pertuis Rouge",
]


def lire_paires(p):
    with (p / "paires26").open() as f:
        t = list(selection(csv.DictReader(f, delimiter=";")))
    if (
        len(t) != 30
        or hashlib.sha256(
            "|".join(x["origine"] + ":" + x["retour"] for x in t).encode()
        ).hexdigest()
        != "9c817113c6f8de9316e1d33beebfda2862da1874209680b1c292095b7ba73b1e"
    ):
        raise ValueError("tirage incomplet")
    collecter(p / "bo", sorted({x[k] for x in t for k in ["origine", "retour"]}))
    for i, x in enumerate(t):
        for k, l in [("origine", "initial"), ("retour", "suivant")]:
            b = (p / "bo" / (x[k] + ".json")).read_bytes()
            r = json.loads(b)
            if (
                r["idweb"] != x[k]
                or normaliser(r["objet"]) != normaliser(x[l])
                or acheteur(r["nomacheteur"]) != acheteur(x["acheteur"])
                or (k == "retour" and x["date"] != r["dateparution"])
            ):
                raise ValueError((i, x[k], r["nomacheteur"], x["acheteur"]))
            x["sha_" + k] = hashlib.sha256(b).hexdigest()
            x["url_" + k] = r["url_avis"]
        yield dict(
            **x,
            motif=MOTIFS[i],
            lecture=(
                "sites distincts"
                if i == 5 or i >= 20
                else (
                    "périmètre incertain"
                    if i in (2, 4, 9, 11, 12, 14, 15)
                    else "fonction plausible"
                )
            ),
        )


if __name__ == "__main__":
    ecrire("lecture26.csv", list(lire_paires(Path(sys.argv[1]))))
