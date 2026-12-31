"""Conserver, pour chaque point, le temps de l'événement et le temps de lecture."""

import csv, io, json, sys
from collections import Counter
from datetime import datetime
from pathlib import Path

from scripts.irve23 import parc, instant
from scripts.echantillons import DOSSIER, ecrire, lire

D = DOSSIER / "instantanes28"


def extraire(raw, compact, ids):
    t = datetime.fromisoformat(compact["fin"])
    if instant(ids, raw, t, enrichir=True) != compact:
        raise ValueError("archive ou cohorte divergente")
    pos = {k: i for i, k in enumerate(ids)}
    out = [None] * len(ids)
    for x in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        i = pos.get(x["id_pdc_itinerance"])
        if i is not None:
            out[i] = [x["horodatage"], x["etat_pdc"]]
    return dict(
        fin=compact["fin"], sha256=compact["sha256"], parc=compact["parc"], points=out
    )


def comparer(x, y, t, u):
    if y is None:
        return "absent"
    if not y[0] or datetime.fromisoformat(y[0]) > u:
        return "date_invalide"
    if not x or not x[0] or datetime.fromisoformat(x[0]) > t:
        return "sans_reference"
    a, b = map(datetime.fromisoformat, (x[0], y[0]))
    if b < a:
        return "regression"
    if a == b:
        return "repete" if x[1] == y[1] else "contradiction"
    return "plus_recent" if b <= t else "apres_lecture"


def bilan(t):
    for a, b in zip(t, t[1:]):
        x, y = map(datetime.fromisoformat, (a["fin"], b["fin"]))
        if y <= x or a["parc"] != b["parc"] or len(a["points"]) != 5179:
            raise ValueError("périmètre")
        c = Counter()
        for i, j in zip(a["points"], b["points"], strict=True):
            k = comparer(i, j, x, y)
            c[k] += 1
            if k in ("plus_recent", "apres_lecture") and i[1] == j[1] == "hors_service":
                c["deux_declarations"] += 1
            if k == "repete" and j[1] == "hors_service":
                c["hors_repete"] += 1
        yield dict(
            debut=a["fin"],
            fin=b["fin"],
            **{
                k: c[k]
                for k in "absent date_invalide sans_reference regression repete contradiction plus_recent apres_lecture deux_declarations hors_repete".split()
            },
        )


def retours(t):
    """Une nouvelle réussite borne le temps depuis le dernier échec, pas la durée réelle."""
    last = {}
    for x in sorted(t, key=lambda z: z["instant"]):
        k = x["service"]
        u = datetime.fromisoformat(x["instant"])
        if k in last and u <= last[k][0]:
            raise ValueError("doublon")
        ok = x["etat"] == "contrôlé"
        if ok and not x["sha"]:
            raise ValueError("preuve absente")
        d = (u - last[k][0]).total_seconds() if k in last else ""
        yield dict(
            service=k,
            instant=x["instant"],
            etat=x["etat"],
            intervalle_s=d,
            retour_observe_s=d if ok and k in last and not last[k][1] else "",
            sha=x["sha"],
        )
        last[k] = u, ok


def compacter(t):
    # Dictionnaire commun aux trois lectures, sans arrondir les fractions de seconde.
    cles = {None: 0}
    indices = []
    for a in t:
        codes = []
        for x in a["points"]:
            k = tuple(x) if x else None
            codes.append(cles.setdefault(k, len(cles)))
        indices.append(dict(a, points=codes))
    return dict(valeurs=list(cles), lectures=indices)


def developper(d):
    vals = d["valeurs"]
    if any(
        type(i) != int or not 0 <= i < len(vals)
        for a in d["lectures"]
        for i in a["points"]
    ):
        raise ValueError("indice")
    return [dict(a, points=[vals[i] for i in a["points"]]) for a in d["lectures"]]


if __name__ == "__main__":
    if len(sys.argv) > 1:
        ids = parc(DOSSIER / "etats22.csv")
        if len(sys.argv) != 7:
            raise ValueError("trois couples brut et compact")
        series = [
            extraire(Path(p).read_bytes(), json.loads(Path(q).read_bytes()), ids)
            for p, q in zip(sys.argv[1::2], sys.argv[2::2])
        ]
        (D / "etats.json").write_text(
            json.dumps(compacter(series), separators=(",", ":")) + "\n"
        )
    ecrire(
        "messages28.csv",
        list(bilan(developper(json.loads((D / "etats.json").read_bytes())))),
    )
    t = lire("parcours27.csv")
    for x in json.loads((D / "parcours.json").read_bytes()):
        t.append(dict(x, sha=x["sha_cible"]))
    ecrire("retours28.csv", list(retours(t)))
