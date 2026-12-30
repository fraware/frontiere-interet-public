"""Rejouer Suite territoriale avec contrôle de disponibilité prolongé."""

from pathlib import Path
import subprocess, sys, hashlib
from scripts.chronometre21 import mesurer
from scripts.echantillons import lire, ecrire

if __name__ == "__main__":
    p = Path(sys.argv[1]).resolve()
    (x,) = [r for r in lire("reprise19.csv") if r["id"] == "suite.territoriale"]
    pg = p / "pg/node_modules/@embedded-postgres/linux-x64/native/bin/postgres"
    node, npm, postgres = [
        subprocess.check_output([exe, "--version"], text=True).strip()
        for exe in ("node", "npm", pg)
    ]
    if node != "v22.16.0" or "18.7" not in postgres:
        raise ValueError((node, postgres))
    resultat = mesurer(p, x, essais_http=45)
    row = dict(node=node, npm=npm, postgres=postgres, relances_http_max=45, **resultat)
    for k in ("installation", "controle"):
        f = p / (x["id"] + "." + k)
        if f.exists():
            row[k + "_sha256"] = hashlib.sha256(f.read_bytes()).hexdigest()
    ecrire("relance23.csv", [row])
    print(row)
