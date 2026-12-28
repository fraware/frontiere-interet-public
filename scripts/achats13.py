"""Conserver les états mensuels, sans confondre SIRET, marché et exécution."""

from scripts.echantillons import lire, ecrire
from scripts.longitudinal import DOSSIERS
from scripts.suivi_sepia import normaliser
from pathlib import Path
import json, sys, re
from collections import defaultdict


def achats(p):
    liens = defaultdict(list)
    for r in lire("candidats_decp.csv"):
        liens[r["acheteur"], r["marche"]].append(r)
    out = []
    variantes = defaultdict(set)
    with p.open() as f:
        for l in f:
            m, i, r = json.loads(l)
            cle = (r["acheteur"]["id"], r["id"])
            if cle not in liens and cle not in DOSSIERS:
                continue
            tit = sorted({str(x["titulaire"]["id"]) for x in r.get("titulaires") or []})
            mods = [x["modification"] for x in r.get("modifications") or []]
            o = normaliser(r["objet"])
            variantes[cle].add((o, r["dateNotification"], tuple(tit)))
            refs = [
                a for a in liens.get(cle, []) if a["mois"] == m and int(a["rang"]) == i
            ]
            out.append(
                dict(
                    mois=m,
                    rang=i,
                    acheteur=cle[0],
                    marche=cle[1],
                    avis=" ".join(sorted(set(a["avis"] for a in refs))),
                    date_concordante=" ".join(
                        sorted(set(a["date_concordante"] for a in refs))
                    ),
                    objet=r["objet"],
                    notification=r["dateNotification"],
                    montant=r["montant"],
                    titulaires=" ".join(tit),
                    modifications=len(mods),
                    historique=" | ".join(
                        str(x.get("id"))
                        + " "
                        + str(x.get("dateNotificationModification"))
                        for x in mods
                    ),
                    reconduction=(
                        "libellé explicite"
                        if re.search(r"\breconduction\b", o)
                        else "non établie"
                    ),
                    service_fait="inconnu",
                )
            )
    for r in out:
        r["variantes"] = len(variantes[r["acheteur"], r["marche"]])
    return out


if __name__ == "__main__":
    ecrire("etats13.csv", achats(Path(sys.argv[1]) / "pistes"))
