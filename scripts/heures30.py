"""Ne compter que les heures closes. Mesurer la sélection à deux niveaux."""

from datetime import datetime
import json, sys
from pathlib import Path
from collections import Counter
from scripts.campagne27 import journal, parc, DOSSIER, ecrire


def generer(rep, fin):
    ids = parc(DOSSIER / "etats22.csv")
    groupes = Counter(i[:5] for i in ids)
    for x in journal(rep, fin):
        frais = None
        if x["etat"] == "lecture":
            h = datetime.fromisoformat(x["heure"])
            r = json.loads((rep / h.strftime("%Y-%m-%d/%H.jsonl")).read_bytes())
            frais = Counter(
                i[:5]
                for i, m in zip(ids, r["moins_une_heure"], strict=True)
                if m == "1"
            )
            if sum(frais.values()) != x["recents"]:
                raise ValueError(h)
        for g, n in sorted(groupes.items()):
            yield dict(
                heure=x["heure"],
                etat=x["etat"],
                reseau=g,
                parc=n,
                recents=frais[g] if frais is not None else "",
                fichier=x["fichier"],
            )


if __name__ == "__main__":
    ecrire(
        "heures30.csv",
        list(generer(Path(sys.argv[1]), datetime.fromisoformat(sys.argv[2]))),
    )
