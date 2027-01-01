"""Quart d'heure UTC de réception, sans interpolation ni report des observations."""

import json, sys, hashlib, subprocess, gzip
from pathlib import Path
from datetime import datetime, timezone, timedelta
from scripts.continuite32 import extraire, IDF
from scripts.echantillons import lire
from scripts.poste32 import heure

DEBUT = datetime(2027, 1, 2, tzinfo=timezone.utc)
PAS = timedelta(minutes=15)
FLUX = {x["flux"]: x["source"] for x in lire("originaux33.csv")[:2]}
GROUPES = (*IDF, "FRS95", "FRS49")
IDS = {
    x["point"]
    for x in lire("points31.csv")
    if x["national2"] and x["point"][:5] in GROUPES
}


def index(a, b):
    if b < a:
        raise ValueError("chronologie")
    i = (a - DEBUT) // PAS
    return i if 0 <= i < 672 and (b - DEBUT) // PAS == i else None


def observer(d, local=False):
    d.mkdir(exist_ok=True, parents=True)
    dates = iter((d / "heures").read_text().split()) if local else None
    t = []
    for flux, url in FLUX.items():
        p = d / url.split("/")[-1]
        x = dict(flux=flux, source=url, debut=next(dates) if local else heure())
        t.append(x)
        try:
            if not local:
                subprocess.run(
                    [
                        "curl",
                        "-fsSL",
                        "--max-time",
                        "70",
                        "--max-filesize",
                        "30000000",
                        url,
                        "-o",
                        str(p),
                    ],
                    check=True,
                )
            x.update(
                fin=next(dates) if local else heure(),
                sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                octets=p.stat().st_size,
            )
            points = extraire(p, x, IDS)
            if any(not v[0].tzinfo for v in points.values()) or not points:
                raise ValueError("données")
            x["points"] = {
                k: [a.isoformat(), b] for k, (a, b) in sorted(points.items())
            }
        except (ValueError, KeyError, OSError, subprocess.SubprocessError) as e:
            x.update(erreur=str(e), fin=heure())
        if not local:
            p.unlink(missing_ok=True)
    with gzip.GzipFile(d / "paire.json.gz", "xb", mtime=0) as f:
        f.write(json.dumps(t, sort_keys=True).encode())
    print(json.dumps([{k: v for k, v in x.items() if k != "points"} for x in t]))
    if any("erreur" in x for x in t):
        raise RuntimeError("paire invalide")


def analyser(d, fin):
    date = datetime.fromisoformat
    slots = set()
    hors = doubles = echecs = 0
    bruts = []
    for fichier in sorted(d.rglob("paire.json.gz")):
        with gzip.open(fichier) as f:
            a, b = json.load(f)
        if [x["source"] for x in (a, b)] != list(FLUX.values()) or [
            x["flux"] for x in (a, b)
        ] != list(FLUX):
            raise ValueError("flux")
        if any("erreur" in x for x in (a, b)):
            echecs += 1
            continue
        dates = [date(x[k]) for x in (a, b) for k in ("debut", "fin")]
        if dates != sorted(dates) or any(
            not x["points"] or not x["points"].keys() <= IDS for x in (a, b)
        ):
            raise ValueError(fichier)
        i = index(dates[0], dates[-1])
        if i is None or dates[-1] > fin:
            hors += 1
            continue
        doubles += i in slots
        slots.add(i)
        bruts.extend((a, b))
    jours = []
    for j in range(7):
        plage = range(96 * j, 96 * (j + 1))
        n = len(slots.intersection(plage))
        manque = sum(i not in slots and DEBUT + (i + 1) * PAS <= fin for i in plage)
        jours.append(
            dict(
                jour=str((DEBUT + j * 96 * PAS).date()),
                observes=n,
                manquants=manque,
                restants=96 - n - manque,
                complet=n == 96 and fin >= DEBUT + (j + 1) * 96 * PAS,
            )
        )
    fenetres = []
    prev = {}
    for x in sorted(bruts, key=lambda r: r["fin"]):
        for g in GROUPES:
            k = x["flux"], g
            p = {i: date(v[0]) for i, v in x["points"].items() if i.startswith(g)}
            if k in prev:
                t, q = prev[k]
                commun = p.keys() & q.keys()
                n = sum(p[i] > q[i] for i in commun)
                if n:
                    fenetres.append(
                        dict(
                            flux=k[0],
                            reseau=g,
                            depuis=t,
                            jusque=x["fin"],
                            avances=n,
                            communs=len(commun),
                        )
                    )
            prev[k] = x["debut"], p
    return dict(
        jours=jours, doubles=doubles, hors=hors, echecs=echecs, progressions=fenetres
    )


if __name__ == "__main__":
    d = Path(sys.argv[2])
    if sys.argv[1] == "bilan":
        print(json.dumps(analyser(d, datetime.now(timezone.utc)), indent=2))
    elif sys.argv[1] in ("collecter", "local"):
        observer(d, sys.argv[1] == "local")
    else:
        raise ValueError("commande")
