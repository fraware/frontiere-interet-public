"""Notation prospective après clôture, sur 181 journées complètes par unité."""

import sys, json, hashlib, re
from pathlib import Path
from datetime import date, timedelta, datetime, timezone
from scripts.fonctions26 import admissible, acheteur, signature
from scripts.suivi_sepia import journee
from scripts.echantillons import lire, ecrire, DOSSIER
from scripts.registre26 import evenement
from collections import defaultdict


def evaluer(t, p, fin):
    cache = {}
    for x in t:
        a = date.fromisoformat(x["debut"])
        z = date.fromisoformat(x["fin"])
        if (z - a).days != 180:
            raise ValueError(x["siren"])
        etat = "en attente"
        y = bs = ref = ids = ""
        if z + timedelta(days=30) <= fin:
            selection = []
            for j in range(181):
                d = a + timedelta(days=j)
                if d not in cache:
                    try:
                        rows, _ = journee(p, d)
                    except FileNotFoundError:
                        cache[d] = None
                    else:
                        cache[d] = defaultdict(list)
                        for r in rows:
                            if (
                                r.get("acheteur")
                                and re.search(
                                    r"r[eé]seau|[eé]clairage public|assainissement|bornes de recharge|eau potable|irve|signalisation lumineuse",
                                    r["objet"] or "",
                                    re.I,
                                )
                                and admissible(r)
                            ):
                                cache[d][acheteur(r["acheteur"])].append(
                                    (d, r, signature(r["objet"]))
                                )
                if cache[d] is None:
                    etat = "archive incomplète"
                    break
                selection.extend(cache[d].get(x["cle"], []))
            else:
                ids = " ".join(
                    evenement(x["objet"], date.fromisoformat(x["centre"]), selection)
                )
                y = int(bool(ids))
                bs = (float(x["probabilite"]) - y) ** 2
                ref = (float(x["reference"]) - y) ** 2
                etat = "évaluable"
        yield dict(
            siren=x["siren"],
            statut=etat,
            observe=y,
            avis=ids,
            brier=bs,
            brier_reference=ref,
        )


if __name__ == "__main__":
    for nom, h in json.loads((DOSSIER / "gel26.json").read_text()).items():
        if hashlib.sha256((DOSSIER / nom).read_bytes()).hexdigest() != h:
            raise ValueError(nom)
    t = list(
        evaluer(
            lire("registre26.csv"), Path(sys.argv[1]), datetime.now(timezone.utc).date()
        )
    )
    ecrire("evaluation26.csv", t)
    for k in ("brier", "brier_reference"):
        v = [x[k] for x in t if x[k] != ""]
        print(k, len(v), sum(v) / len(v) if v else "indéterminé")
