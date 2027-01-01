"""Visibilité de lots de nouveaux horodatages. Mémoire bornée par deux paires."""

import gzip, json, sys
from pathlib import Path
from datetime import datetime
from scripts.campagne34 import DEBUT, PAS, FLUX, IDS, GROUPES, index


def lire_paire(p):
    with gzip.open(p) as f:
        a, b = json.load(f)
    if [v["source"] for v in (a, b)] != list(FLUX.values()) or [
        v["flux"] for v in (a, b)
    ] != list(FLUX):
        raise ValueError(p)
    return a, b


def comparer(avant, apres, g):
    parc = {i for i in IDS if i.startswith(g)}
    commun = parc & avant["points"].keys() & apres["points"].keys()

    def diff(i):
        return (
            datetime.fromisoformat(apres["points"][i][0])
            - datetime.fromisoformat(avant["points"][i][0])
        ).total_seconds()

    changements = [diff(i) for i in commun]
    n = sum(v > 0 for v in changements)
    delai = datetime.fromisoformat(apres["fin"]) - datetime.fromisoformat(
        avant["debut"]
    )
    if delai.total_seconds() < 0:
        raise ValueError("ordre")
    return dict(
        reseau=g,
        flux=avant["flux"],
        debut=avant["debut"],
        fin=apres["fin"],
        secondes=delai.total_seconds(),
        communs=len(commun),
        parc=len(parc),
        avances=n,
        reculs=sum(v < 0 for v in changements),
        seuils_pct=[
            q
            for q in (25, 50, 75)
            if 100 * len(commun) >= 95 * len(parc) and 100 * n >= q * len(parc)
        ],
    )


def analyser(d, fin):
    slots = {}
    hors = echecs = doubles = 0
    for p in sorted(d.rglob("paire.json.gz")):
        a, b = lire_paire(p)
        if "erreur" in a or "erreur" in b:
            echecs += 1
            continue
        dates = [datetime.fromisoformat(x[k]) for x in (a, b) for k in ("debut", "fin")]
        if dates != sorted(dates) or any(
            not x["points"] or not x["points"].keys() <= IDS for x in (a, b)
        ):
            raise ValueError(p)
        i = index(dates[0], dates[-1])
        if i is None or dates[-1] > fin:
            hors += 1
            continue
        if i in slots:
            doubles += 1
        slots[i] = min((dates[-1], p), slots.get(i, (dates[-1], p)))
    prev = None
    fenetres = []
    for i, (_, p) in sorted(slots.items()):
        pair = lire_paire(p)
        if prev is not None:
            for a, b in zip(prev, pair):
                for g in GROUPES:
                    r = comparer(a, b, g)
                    if r["avances"] or r["reculs"]:
                        fenetres.append(dict(quarts_ecoules=i - dernier, **r))
        prev, dernier = pair, i
    jours = []
    for j in range(7):
        plage = range(96 * j, 96 * (j + 1))
        n = sum(i in slots for i in plage)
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
    return dict(
        jours=jours, hors=hors, echecs=echecs, doubles=doubles, fenetres=fenetres
    )


if __name__ == "__main__":
    from datetime import timezone

    print(json.dumps(analyser(Path(sys.argv[1]), datetime.now(timezone.utc)), indent=2))
