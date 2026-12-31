"""Chercher des identités candidates uniquement dans les pièces de chaque côté."""

from collections import defaultdict
import hashlib, sys, json, re
from pathlib import Path
import ijson
from scripts.perimetres27 import unite, normaliser, comparer
from scripts.echantillons import lire, ecrire
from scripts.notifications25 import SHA

GEO = "https://geo.api.gouv.fr/communes?fields=nom,code,siren,codesPostaux"


def recherche(p):
    communes = (p / "communes27").read_bytes()
    if (
        hashlib.sha256(communes).hexdigest()
        != "5539aa16b1d8cad3f095c3a9141b7c3a2ee13d4a3acad8e094c1c1fc7ba691c5"
    ):
        raise ValueError("édition communale")
    geo = defaultdict(list)
    for x in json.loads(communes):
        if unite(x.get("siren")):
            geo[normaliser(x["nom"])].append(x)
    rangs = {int(x["rang"]): x for x in lire("notifications25.csv")}
    liens = defaultdict(set)
    with (p / "national").open("rb") as f:
        if hashlib.file_digest(f, "sha1").hexdigest() != SHA:
            raise ValueError("national")
        f.seek(0)
        for i, x in enumerate(ijson.items(f, "marches.item"), 1):
            if i not in rangs:
                continue
            y = rangs.pop(i)
            if str(x["id"]) != y["marche"] or x["acheteur.id"] != y["acheteur"]:
                raise ValueError(i)
            if unite(y["acheteur"]):
                liens[y["origine"]].add(unite(y["acheteur"]))
    if rangs:
        raise ValueError("lignes manquantes")
    index = {}
    for x in lire("perimetres27.csv"):
        k = x["avis"]
        a = json.load((p / "a27" / (k + ".json")).open())
        ident = json.loads(a["donnees"]).get("IDENTITE", {})
        nom = normaliser(a["nomacheteur"])
        m = re.fullmatch(r"(?:mairie|ville|commune) (?:de |d )?(.+)", nom)
        candidats = []
        if m and m[1] == re.sub(r" cedex.*$", "", normaliser(ident.get("VILLE", ""))):
            candidats = [
                y for y in geo[m[1]] if y["code"][:2] == str(ident.get("CP", ""))[:2]
            ]
        c = candidats[0] if len(candidats) == 1 else {}
        options = liens[k] | {c.get("siren", ""), x["siren"]}
        options.discard("")
        index[k] = dict(
            avis=k,
            declare=x["siren"],
            commune=c.get("siren", ""),
            insee=c.get("code", ""),
            decp=" ".join(sorted(liens[k])),
            siren=next(iter(options)) if len(options) == 1 else "",
            conflit=int(len(options) > 1),
        )
    return index


if __name__ == "__main__":
    i = recherche(Path(sys.argv[1]))
    ecrire("unites27.csv", list(i.values()))
    t = {
        x["avis"]: dict(x, siren=i[x["avis"]]["siren"])
        for x in lire("perimetres27.csv")
    }
    ecrire(
        "convergences27.csv",
        [comparer(x, t[x["origine"]], t[x["retour"]]) for x in lire("candidats26.csv")],
    )
