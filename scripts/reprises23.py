"""Rejouer les trois archives figées dans une seconde pile logicielle."""

from scripts.essais22 import produire
from scripts.echantillons import ecrire
from pathlib import Path
import subprocess, sys


def executer(p):
    node = p / "tool/node_modules/node-linux-x64/bin/node"
    pg = p / "pg/node_modules/@embedded-postgres/linux-x64/native/bin/postgres"
    versions = [
        subprocess.check_output([q, "--version"], text=True).strip()
        for q in (node, pg, "node", "npm")
    ]
    if versions[0] != versions[2]:
        raise ValueError(versions)
    t = []
    for x in produire(p, 1):
        t.append(dict(node=versions[0], postgres=versions[1], npm=versions[3], **x))
        print(t[-1], flush=True)
        ecrire("reprises23.csv", t)


if __name__ == "__main__":
    executer(Path(sys.argv[1]).resolve())
