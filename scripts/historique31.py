"""Reconstituer l'historique des vagues depuis les archives immuables des exécutions."""

import json, sys
from pathlib import Path
from datetime import datetime
from scripts.sondes30 import episodes, CIBLES


def historique(d):
    t = []
    for p in sorted(d.rglob("rapprochement.json")):
        r = json.loads(p.read_bytes())
        if len(r) != len(CIBLES) or {a["service"] for a in r} != set(CIBLES):
            raise ValueError(p)
        for x in r:
            if x["postes"] < 2 or datetime.fromisoformat(
                x["fin"]
            ) < datetime.fromisoformat(x["debut"]):
                raise ValueError(p)
            t.append(x)
    if not t or len({(x["service"], x["debut"]) for x in t}) != len(t):
        raise ValueError("vagues manquantes ou doublon")
    return dict(
        observations=sorted(t, key=lambda x: (x["debut"], x["service"])),
        episodes=list(episodes(t)),
    )


if __name__ == "__main__":
    print(json.dumps(historique(Path(sys.argv[1])), ensure_ascii=False))
