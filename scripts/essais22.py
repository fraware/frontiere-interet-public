"""Rejouer les trois composants avec mêmes options, caches vierges et mesures du processus."""

from scripts.chronometre21 import mesurer
from scripts.echantillons import lire, ecrire
from pathlib import Path
import sys, hashlib, time


def produire(p, n):
    for i in range(n):
        t = lire("reprise19.csv")
        for x in (t if i % 2 == 0 else t[::-1]):
            debut = time.monotonic()
            try:
                r = mesurer(p, x)
            except RuntimeError:
                r = dict(
                    id=x["id"],
                    archive=x["sha256"],
                    preparation_s="",
                    installation_s="",
                    construction_et_base_s="",
                    controle_s="",
                    total_s=round(time.monotonic() - debut, 2),
                    code="installation interrompue",
                )
            yield dict(
                essai=i + 1,
                **r,
                journaux=" | ".join(
                    f.suffix[1:] + "=" + hashlib.sha256(f.read_bytes()).hexdigest()
                    for f in sorted(p.glob(x["id"] + ".*"))
                    if f.suffix in (".construction", ".controle", ".installation")
                    and f.stat().st_mtime
                    >= time.time() - (time.monotonic() - debut) - 0.25
                ),
            )


if __name__ == "__main__":
    t = []
    for x in produire(Path(sys.argv[1]).resolve(), int(sys.argv[2])):
        t.append(x)
        print(x, flush=True)
        ecrire("essais22.csv", t)
