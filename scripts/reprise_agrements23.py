"""Reprendre Agréments avec sa version Node déclarée en gardant PostgreSQL 18."""

from scripts.chronometre21 import mesurer
from scripts.echantillons import lire, ecrire
import sys, subprocess
from pathlib import Path

if __name__ == "__main__":
    p = Path(sys.argv[1]).resolve()
    (x,) = [x for x in lire("reprise19.csv") if x["id"].startswith("agrements")]
    versions = [
        subprocess.check_output([p / v, "--version"], text=True).strip()
        for v in [
            "tool/node_modules/node-linux-x64/bin/node",
            "pg/node_modules/@embedded-postgres/linux-x64/native/bin/postgres",
        ]
    ]
    ecrire(
        "agrements23.csv",
        [dict(node=versions[0], postgres=versions[1], **mesurer(p, x))],
    )
