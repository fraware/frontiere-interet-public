"""Reprendre les appels manquants sans changer les bornes ou la cohorte."""

from scripts.echantillons import lire, ecrire
from scripts.activite17 import obtenir
from pathlib import Path
import sys, hashlib


def reprendre(d):
    d.mkdir(exist_ok=True, parents=True)
    for r in lire("cohorte18.csv"):
        original = r["etat"]
        digest = ""
        if original == "indisponible":
            p = d / (r["id"] + "." + r["horizon"])
            v = obtenir(p, r["source"])
            digest = hashlib.sha256(p.read_bytes()).hexdigest()
            if not isinstance(v, list) or len(v) > 1:
                raise ValueError(p)
            r["etat"] = "aucune révision"
            if v:
                x = v[0]
                t = x["commit"]["committer"]["date"]
                u = x["html_url"]
                if not r["debut"] <= t[:10] < r["fin_exclue"] or not u.endswith(
                    "/commit/" + x["sha"]
                ):
                    raise ValueError(p)
                r.update(etat="révision", date_revision=t, preuve=u)
        yield dict(**r, initial=original, empreinte_reprise=digest)


if __name__ == "__main__":
    ecrire("observation19.csv", list(reprendre(Path(sys.argv[1]))))
