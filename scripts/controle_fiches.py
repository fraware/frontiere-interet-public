"""Comparer dates et phases du catalogue aux calendriers HTML, sans nouvelle collecte."""

from datetime import date
from hashlib import sha256
from pathlib import Path
import re
import sys
from scripts.echantillons import GEL, lire

NOMS = {
    "En investigation": "investigation",
    "En construction": "construction",
    "En accélération": "acceleration",
    "En consolidation": "consolidation",
    "Investigation non concluante": "abandon-investigation",
    "Transféré": "transfere",
    "Arrêté": "abandon",
    "Opéré au sein du réseau": "opere",
}
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()


def verifier(dossier):
    vus = set()
    nb = 0
    for r in lire("cohorte.csv") + lire("lancements.csv"):
        p = (dossier / r["id"]).read_bytes()
        if sha256(p).hexdigest() != r["empreinte_fiche"]:
            raise ValueError(r["id"])
        phases = []
        for nom, j, m, a in re.findall(
            r"<strong>([^<>]+)</strong><br/>(\d+)(?:er)? (\w+) (\d{4})", p.decode()
        ):
            d = date(
                int(a), MOIS.index(m.replace("aout", "août")) + 1, int(j)
            ).isoformat()
            if d <= GEL:
                phases.append(d + " " + NOMS[nom])
        if sorted(phases) != sorted(r["phases"].split(" | ")):
            raise ValueError((r["id"], phases, r["phases"]))
        if r["id"] not in vus:
            nb += len(phases)
        vus.add(r["id"])
    return len(vus), nb


if __name__ == "__main__":
    print(verifier(Path(sys.argv[1])))
