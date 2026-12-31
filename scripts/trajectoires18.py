"""Qualifier ce que les titres et les attributions permettent de distinguer."""

from scripts.registre15 import corpus, lire, ecrire, normaliser
from scripts.indicateurs17 import concentration, couverture
import re, json
from pathlib import Path


def qualifier(t):
    t = normaliser(t)
    if re.search(r"\brelance(s|e)?\b", t):
        return "relance annoncée"
    if re.search(r"\bextension\b", t):
        return "extension matérielle ou fonctionnelle annoncée"
    if re.search(r"\brenouvellement (du marche|du contrat|de l accord cadre)\b", t):
        return "renouvellement contractuel annoncé"
    if "renouvellement" in t:
        return "objet du renouvellement à contrôler"
    return ""


def evenements():
    index = {r["id"]: r for r in lire("retours17.csv")}
    for r in corpus():
        if r["stade"] != "consultation" or r["lecture"] in (
            "écarté",
            "à arbitrer",
            "indécis",
        ):
            continue
        prec = index.get(r["id"], {}).get("precedent", "")
        signal = qualifier(r["objet"])
        if signal or prec:
            yield dict(
                id=r["id"],
                precedent=prec,
                signal=signal or "nouvelle publication de même fonction",
                reconduction="non démontrée",
                remplacement="non démontré",
                source=r["source"],
            )


def retrait():
    t = lire("continuite16.csv")
    for champ in ("strict", "élargi"):
        p = [
            r
            for r in t
            if r["lot_b"] and (champ == "élargi" or r["portee"].startswith("même"))
        ]
        for k, key in [("avant", "avis_a"), ("apres", "avis_b")]:
            lots = [set(x[k].split(" | ")) for x in p]
            for fournisseur in sorted(set.union(*lots)):
                touches = [l for l in lots if fournisseur in l]
                bas, haut = couverture([None] * len(touches), 90)
                yield dict(
                    champ=champ,
                    avis=p[0][key],
                    **concentration(lots),
                    retrait=fournisseur,
                    exposes=len(touches),
                    autre_titulaire=sum(len(l) > 1 for l in touches),
                    continuite_technique="non observée",
                    essais_reprise=0,
                    borne_basse=str(bas),
                    borne_haute=str(haut),
                )


def seuil(cout, maintien, transition, horizon, taux):
    if min(cout, maintien, transition, taux) < 0 or not 1 <= horizon <= 30:
        raise ValueError()
    return (
        cout
        + maintien
        + transition / sum((1 + taux) ** (-i) for i in range(1, horizon + 1))
    )


if __name__ == "__main__":
    ev = list(evenements())
    ecrire("evenements18.csv", ev)
    ecrire("retrait18.csv", list(retrait()))
    ref = lire("couts16.csv")
    ecrire(
        "seuils18.csv",
        [
            dict(
                programme=x["programme"],
                categorie=x["categorie"],
                poste=x["global_eur"],
                transition=t,
                maintien=m,
                ans=n,
                taux_pct=3,
                seuil_annuel=round(seuil(int(x["global_eur"]), m, t, n, 0.03), 2),
            )
            for x in ref
            for t in (0, 50000, 150000)
            for m in (0, 20000, 50000)
            for n in (3, 5, 10)
        ],
    )
    Path("demande/annexe18.json").write_text(
        json.dumps(dict(couts=ref, signaux=ev), ensure_ascii=False, indent=1) + "\n"
    )
