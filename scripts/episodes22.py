"""Chronométrer les séquences de messages. Une fin inconnue reste censurée."""

from scripts.echantillons import lire, ecrire
from collections import defaultdict
from datetime import datetime


def episodes(releves, etats):
    changements = defaultdict(list)
    for r in etats:
        changements[r["i"]].append(r)
    prev = {}
    actifs = {}
    dernier = None
    precedent = None

    def fin(k, motif, i="", t=None):
        r = actifs.pop(k)
        return dict(
            **r,
            fin=motif,
            retour=i,
            message_retour=t or "",
            secondes=(
                (t - r["message"]).total_seconds()
                if t and r["debut"] == "transition"
                else ""
            ),
        )

    for s in releves:
        i = s["i"]
        now = datetime.fromisoformat(s["fin"])
        if not s["sha256"] or (
            dernier and not 0 < (now - dernier).total_seconds() <= 120
        ):
            for k in sorted(actifs):
                yield fin(k, "rupture de collecte")
            prev = {}
        if not s["sha256"]:
            continue
        dernier = now
        for x in changements[i]:
            k = x["point"]
            v = x["etat"]
            t = datetime.fromisoformat(x["message"]) if x["message"] else None
            a, b = prev.get(k, ("", None))
            fiable = precedent and b and t and b < t <= now and b <= precedent
            if k in actifs and (v != "hors_service" or not fiable):
                if fiable and v == "en_service":
                    yield fin(k, "retour publié", i, t)
                else:
                    yield fin(k, "état ou horloge incertain")
            if v == "hors_service" and k not in actifs:
                actifs[k] = dict(
                    point=k,
                    i=i,
                    debut="transition" if a == "en_service" and fiable else "inconnu",
                    message=t or "",
                )
            prev[k] = v, t
        precedent = now
    for k in sorted(actifs):
        yield fin(k, "fin de suivi")


if __name__ == "__main__":
    ecrire("episodes22.csv", list(episodes(lire("releves22.csv"), lire("etats22.csv"))))
