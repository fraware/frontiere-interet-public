"""Conserver les témoins négatifs et ne comparer que les passages contemporains."""

import json, sys
from pathlib import Path
from datetime import datetime
from scripts.echantillons import lire, ecrire
from scripts.sondes30 import vague


def technique(d):
    sources = {r["id"]: r["sha256"] for r in lire("reprise19.csv")}
    out = []
    for p in sorted(d.glob("16*.json")):
        r = json.loads(p.read_bytes())

        def liste(k):
            return [
                json.loads(l.split(" ", 1)[1])
                for l in r["obs"]
                if l.startswith(k + " ")
            ]

        (t,) = [l.split() for l in r["obs"] if l.startswith("DUREE37 ")]
        (sql,) = liste("SQL37")
        outils = {x["id"]: x for x in liste("OUTIL37")}
        for x in liste("OBS37"):
            if sources[x["id"]] != x["archive"] or t[1] != x["architecture"]:
                raise ValueError(p)
            pilote = x["variante"] == "postgres.js"
            out.append(
                dict(
                    job=r["id"],
                    serie=r["run"],
                    outils_communs_s=t[2],
                    versions=" / ".join(outils[x["id"]]["versions"]),
                    **x,
                    requetes_pilote=sum(sql.values()) if pilote else "",
                    lectures=sql["SELECT"] if pilote else "",
                    insertions=sql["INSERT"] if pilote else "",
                )
            )
    ecrire("reprises37.csv", out)


def reseaux(d):
    postes = {"local": (d / "local.jsonl").read_text().splitlines()}
    for p in sorted(d.glob("16*.json")):
        postes[p.stem] = json.loads(p.read_bytes())["obs"]
    if len(postes) != 3:
        raise ValueError("postes")
    serie = []
    for k, v in postes.items():
        if len(v) != 8:
            raise ValueError(k)
        for i, s in enumerate(v):
            x = json.loads(s.removeprefix("SERIE37 "))
            if (
                x["numero"] != i
                or not x["avant"]["asn"]
                or x["avant"]["asn"] != x["apres"]["asn"]
            ):
                raise ValueError(k)
            for t in x["mesure"]["parcours"]:
                serie.append(dict(poste=k, asn=x["avant"]["asn"], numero=i, **t))
    ecrire("sondes37.csv", serie)
    out = []
    for i in range(8):
        lot = {
            k: [x for x in serie if x["poste"] == k and x["numero"] == i]
            for k in postes
        }
        for r in vague(lot):
            z = [x for v in lot.values() for x in v if x["service"] == r["service"]]
            etat = r["etat"]
            if (
                len({x["asn"] for x in z}) < 2
                or (
                    datetime.fromisoformat(r["fin"])
                    - datetime.fromisoformat(r["debut"])
                ).total_seconds()
                > 120
            ):
                etat = "incomparable"
            elif etat == "discordance" and r["refus"]:
                etat = "refus différentiel"
            elif etat == "indéterminé" and all(x["sha_cible"] for x in z):
                etat = "contenu non validé"
            out.append(dict(numero=i, **r, lecture=etat))
    ecrire("vagues37.csv", out)


if __name__ == "__main__":
    d = Path(sys.argv[1])
    technique(d / "tech")
    reseaux(d / "postes")
