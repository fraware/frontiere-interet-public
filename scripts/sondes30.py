"""Concordance des parcours par vague, avec bornes de rétablissement."""

import json, sys
from datetime import datetime
from pathlib import Path
from scripts.parcours24 import CIBLES


def vague(postes):
    if len(postes) < 2:
        raise ValueError("deux postes requis")
    for lignes in postes.values():
        if len(lignes) != len(CIBLES) or {a["service"] for a in lignes} != set(CIBLES):
            raise ValueError("vague incomplète")
    for nom in sorted(CIBLES):
        t = [
            next(a for a in lignes if a["service"] == nom) for lignes in postes.values()
        ]
        if len({(a["entree"], a["cible"]) for a in t}) != 1:
            raise ValueError("cibles distinctes")
        debut = min(datetime.fromisoformat(x["instant"]) for x in t)
        fin = max(datetime.fromisoformat(x["fin"]) for x in t)
        if any(
            datetime.fromisoformat(a["fin"]) < datetime.fromisoformat(a["instant"])
            for a in t
        ):
            raise ValueError("temps")
        ok = sum(x["etat"] == "contrôlé" for x in t)
        refuse = sum(x["resultat"] in ("HTTP 401", "HTTP 403", "HTTP 429") for x in t)
        incidents = sum(
            x["resultat"] in ("HTTP 500", "HTTP 502", "HTTP 503", "HTTP 504") for x in t
        )
        if (fin - debut).total_seconds() > 300:
            etat = "asynchrone"
        elif ok == len(t):
            etat = "réussite"
        elif ok:
            etat = "discordance"
        elif refuse == len(t):
            etat = "accès restreint"
        elif incidents == len(t):
            etat = "erreur serveur concordante"
        else:
            etat = "indéterminé"
        yield dict(
            service=nom,
            debut=debut.isoformat(),
            fin=fin.isoformat(),
            postes=len(t),
            succes=ok,
            refus=refuse,
            etat=etat,
        )


def episodes(t):
    """Minimum/maximum sous hypothèse d'un seul incident, entre deux succès."""
    for nom in sorted({x["service"] for x in t}):
        avant = None
        pile = []
        for a in sorted(
            (x for x in t if x["service"] == nom),
            key=lambda x: datetime.fromisoformat(x["debut"]),
        ):
            if a["etat"] == "erreur serveur concordante":
                pile.append(a)
                continue
            if pile:

                def secondes(fin, debut):
                    return max(
                        0,
                        (
                            datetime.fromisoformat(fin) - datetime.fromisoformat(debut)
                        ).total_seconds(),
                    )

                borne = (
                    secondes(a["fin"], avant["debut"])
                    if avant and a["etat"] == "réussite"
                    else None
                )
                yield dict(
                    service=nom,
                    depuis=pile[0]["debut"],
                    constats=len(pile),
                    minimum_s=secondes(pile[-1]["debut"], pile[0]["fin"]),
                    maximum_s=borne,
                )
                pile = []
            avant = a if a["etat"] == "réussite" else None
        if pile:
            yield dict(
                service=nom,
                depuis=pile[0]["debut"],
                constats=len(pile),
                minimum_s=max(
                    0,
                    (
                        datetime.fromisoformat(pile[-1]["debut"])
                        - datetime.fromisoformat(pile[0]["fin"])
                    ).total_seconds(),
                ),
                maximum_s=None,
            )


if __name__ == "__main__":
    d = Path(sys.argv[1])
    s = list(
        vague(
            {
                p.parent.name: json.loads(p.read_bytes())
                for p in d.glob("*/parcours.json")
            }
        )
    )
    print(json.dumps(s, ensure_ascii=False))
    if any(x["etat"] == "erreur serveur concordante" for x in s):
        sys.exit("Erreurs serveur concordantes")
