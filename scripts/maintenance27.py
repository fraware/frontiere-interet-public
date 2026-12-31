"""Recenser les conditions héritées sans activer de tâches de publication."""

from pathlib import Path
import re
from scripts.echantillons import ecrire


def diagnostic():
    for p in sorted(Path(".github/workflows").glob("*.yml")):
        s = p.read_text()
        lignes = [
            i
            for i, l in enumerate(s.splitlines(), 1)
            if "github.repository == 'fraware/frontiere-institut-interet-public'" in l
        ]
        if lignes:
            yield dict(
                fichier=p.name,
                lignes=" ".join(map(str, lignes)),
                programmation=int(bool(re.search(r"^\s*-\s*cron\s*:", s, re.M))),
                droits_ecriture=int(bool(re.search(r":\s*write\b", s))),
                source="https://github.com/fraware/frontiere-interet-public/blob/main/"
                + str(p),
            )


if __name__ == "__main__":
    ecrire("conditions_heritees.csv", list(diagnostic()))
