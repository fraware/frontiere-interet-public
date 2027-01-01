"""Valider les traces des exécutions et dénombrer les origines réseau."""

from scripts.echantillons import lire, ecrire
from scripts.sondes30 import vague
from pathlib import Path
import json, sys


def technique(d):
    attendu = {x["id"]: x["sha256"] for x in lire("reprise19.csv")}
    for id, arch in [("164698861390", "arm64"), ("164698861570", "x64")]:
        t = json.loads((d / "tech" / (id + ".json")).read_text())
        if len(t["obs"]) != 6 or len(t["m"]) != 6 or str(t["id"]) != id:
            raise ValueError(id)
        for i, nom in enumerate(attendu):
            for j in (0, 1):
                x = t["obs"][2 * i + j]
                k, n, total, absents, blobs = t["m"][2 * i + j].split()
                v = ("typescript" if n == "estime" else "pg") if j else "origine"
                if (
                    (
                        k,
                        n,
                        x["id"],
                        x["archive"],
                        x["variante"],
                        x["architecture"],
                        x["code"],
                    )
                    != ("MIROIR36", nom, nom, attendu[nom], v, arch, 0)
                    or not 0 < int(blobs) <= int(total) - int(absents)
                    or t["m"][2 * i] != t["m"][2 * i + 1]
                ):
                    raise ValueError(nom)
                yield dict(
                    journal=id, entrees=total, non_copiees=absents, archives=blobs, **x
                )


def postes(d):
    t = {
        p.stem: json.loads(p.read_bytes())["obs"]
        for p in (d / "postes").glob("16*.json")
    }
    t["local"] = [
        json.loads(l.removeprefix("SERIE36 "))
        for l in (d / "postes/local.jsonl").read_text().splitlines()
    ]
    if len(t) != 3 or any(len(l) != 3 for l in t.values()):
        raise ValueError("relevés")
    for i in range(3):
        origines = set()
        for observations in t.values():
            r = observations[i]
            a = r["avant"]["asn"]
            if not a or a != r["apres"]["asn"] or r["numero"] != i:
                raise ValueError(i)
            origines.add(a)
        if len(origines) < 2:
            raise ValueError("sortie unique")
        for r in vague({k: v[i]["mesure"]["parcours"] for k, v in t.items()}):
            yield dict(vague=i + 1, origines=",".join(sorted(origines)), **r)


if __name__ == "__main__":
    d = Path(sys.argv[1])
    ecrire("postes36.csv", list(postes(d)))
    ecrire("reprises36.csv", list(technique(d)))
