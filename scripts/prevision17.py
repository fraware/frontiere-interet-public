"""Tester une nouvelle publication de fonction proche après une coupure annuelle."""

from collections import defaultdict
from scripts.retours17 import corpus, normaliser, scores, ecrire


def termes(s):
    return set(normaliser(s).split()) - set(
        "du de d la le a en par les des pour et l au sur une un aux dans ou avec marche accord cadre lot".split()
    )


def proche(a, b, seuil):
    u, v = termes(a), termes(b)
    return len(u & v) >= 4 and len(u & v) >= seuil * len(u | v)


def cas(seuil):
    obs = defaultdict(lambda: defaultdict(list))
    for r in corpus():
        if r["stade"] == "consultation" and normaliser(r["acheteur"]):
            obs[normaliser(r["acheteur"]), r["secteur"]][int(r["exercice"])].append(r)

    def lignes(y):
        for key, ann in sorted(obs.items()):
            if not ann.get(y):
                continue
            ids = {r["procedure"] or r["id"] for r in ann[y]}
            hits = sorted(
                {
                    b["id"]
                    for b in ann.get(y + 1, [])
                    if (b["procedure"] or b["id"]) not in ids
                    and any(proche(a["objet"], b["objet"], seuil) for a in ann[y])
                }
            )
            yield key, len(ids), hits

    entrainement = list(lignes(2023))
    for (a, s), n, hits in lignes(2024):

        def proba(e):
            return round((sum(bool(h) for _, _, h in e) + 1) / (len(e) + 2), 8)

        yield dict(
            seuil=seuil,
            acheteur=a,
            secteur=s,
            procedures=n,
            retour=int(bool(hits)),
            avis=" ".join(hits),
            probabilite=proba([r for r in entrainement if (r[1] >= 2) == (n >= 2)]),
            reference=proba(entrainement),
        )


if __name__ == "__main__":
    t = []
    m = []
    for seuil in (0.4, 0.6, 0.8):
        rows = list(cas(seuil))
        t.extend(rows)
        m.extend(dict(seuil=seuil, **r) for r in scores(rows))
    ecrire("validation17.csv", m)
    ecrire("proches17.csv", [r for r in t if r["retour"]])
