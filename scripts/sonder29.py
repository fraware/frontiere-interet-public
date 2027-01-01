"""Lecture publique unique. Conserver l'heure de fin et l'origine du contrôle."""

import json, subprocess, re
from datetime import datetime, timezone
from scripts.parcours24 import produire


def lecture(url):
    resultat = subprocess.run(
        ["curl", "-fsS", "--max-time", "45", "--max-filesize", "5000000", url],
        capture_output=True,
    )
    if resultat.returncode:
        motif = re.search(rb"returned error: (\d{3})", resultat.stderr)
        raise ValueError(
            "HTTP " + motif[1].decode() if motif else "curl " + str(resultat.returncode)
        )
    return resultat.stdout


if __name__ == "__main__":
    print(
        json.dumps(
            [
                dict(x, fin=datetime.now(timezone.utc).isoformat())
                for x in produire(lecture)
            ],
            ensure_ascii=False,
        )
    )
