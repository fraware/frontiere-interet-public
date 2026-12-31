"""Relevés bornés de la consolidation IRVE, sans interpolation entre collectes."""

from datetime import datetime, timezone
from pathlib import Path
import subprocess, sys, time, json, hashlib

URL = "https://proxy.transport.data.gouv.fr/resource/consolidation-nationale-irve-dynamique"


def collecter(rep, n, intervalle):
    rep.mkdir(exist_ok=True, parents=True)
    for i in range(n):
        t = time.monotonic()
        debut = datetime.now(timezone.utc)
        f = rep / debut.strftime("%Y%m%dT%H%M%SZ.csv")
        if f.exists():
            raise FileExistsError(f)
        r = subprocess.run(
            ["curl", "-fsSL", "--max-time", "55", URL], capture_output=True
        )
        fin = datetime.now(timezone.utc)
        ok = r.returncode == 0 and b"id_pdc_itinerance" in r.stdout[:200]
        if ok:
            f.write_bytes(r.stdout)
        ligne = dict(
            fichier=f.name,
            debut=debut.isoformat(),
            fin=fin.isoformat(),
            code=r.returncode,
            sha256=hashlib.sha256(r.stdout).hexdigest() if ok else "",
        )
        with (rep / "releves.jsonl").open("a") as h:
            print(json.dumps(ligne), file=h)
        if i + 1 < n:
            time.sleep(max(0, intervalle - (time.monotonic() - t)))


if __name__ == "__main__":
    collecter(Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]))
