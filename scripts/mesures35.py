"""Contrôles croisés sur extraits conservés, sans requête réseau."""

from pathlib import Path
from datetime import datetime
from collections import defaultdict
import hashlib, json, sys
from scripts.echantillons import DOSSIER, ecrire, lire
from scripts.sondes30 import vague
from scripts.instruction35 import fiche


def reseaux():
    groupes = defaultdict(list)
    for k in ["mac", "x64", "arm", "local"]:
        x = json.loads((DOSSIER / "observations35" / f"{k}.json").read_bytes())
        a = x["avant"]["asn"]
        if not a or a != x["apres"]["asn"]:
            raise ValueError(k)
        groupes[a].append(x["mesure"]["parcours"])
    if len(groupes) < 2:
        raise ValueError("réseau unique")
    for a, items in groupes.items():
        for i in range(len(items[0])):
            if (
                len({(t[i]["service"], t[i]["etat"], t[i]["resultat"]) for t in items})
                != 1
            ):
                raise ValueError("désaccord interne")
    for x in vague(
        {a + str(i): t for a, g in groupes.items() for i, t in enumerate(g)}
    ):
        yield dict(**x, sorties=len(groupes), asn=",".join(sorted(groupes)))


def sessions():
    for k in ("1", "2"):
        t = [x for x in lire("belib35.csv") if x["vague"] == k]
        for sec in (0, 1, 60, 300, None):
            a = [
                r
                for r in t
                if r["comparaison"] != "non comparable"
                and (
                    sec is None
                    or abs(
                        (
                            datetime.fromisoformat(r["instant"])
                            - datetime.fromisoformat(r["instant_amont"])
                        ).total_seconds()
                    )
                    <= sec
                )
            ]
            yield dict(
                vague=k,
                tolerance_s="libre" if sec is None else sec,
                n=len(a),
                ecarts=sum(r["comparaison"] == "écart" for r in a),
                declarations_charge=sum(r["statut"].startswith("Occupé") for r in a),
            )


def instruction(d):
    for x in map(json.loads, (d / "lecture.jsonl").read_text().splitlines()):
        f = d / "activite" / (x["avis"] + ".json")
        if hashlib.sha256(f.read_bytes()).hexdigest() != x["sha256"] or x["ns"] <= 0:
            raise ValueError(f)
        y = fiche(f)
        yield dict(
            avis=y["avis"],
            profil=x["profil"],
            debut=x["debut"],
            secondes=x["ns"] / 1e9,
            decision=x["motif"],
            url=json.loads((d / "boamp.json").read_text())["activite/" + f.name]["url"],
        )


def technique():
    for p in sorted((DOSSIER / "observations35").glob("16*.json")):
        t = json.loads(p.read_bytes())
        for i in range(3):
            a, c, b = t[i], t[3 + 2 * i], t[4 + 2 * i]
            if (
                a["id"] != b["id"]
                or a["archive"] != b["archive"]
                or a["code"]
                or b["code"]
                or len(c) != 4
                or not all(c.values())
            ):
                raise ValueError(p)
            yield dict(
                architecture=b["architecture"],
                application=a["id"],
                temoin_s=a["total_s"],
                modifie_s=b["total_s"],
                copies=sum(map(len, c.values())),
                journal=p.stem,
            )


if __name__ == "__main__":
    ecrire("postes35.csv", list(reseaux()))
    ecrire("alignement35.csv", list(sessions()))
    ecrire("instruction35.csv", list(instruction(Path(sys.argv[1]))))
    ecrire("reprises35.csv", list(technique()))
