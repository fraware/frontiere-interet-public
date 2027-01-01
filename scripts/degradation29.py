"""Tester une reprise isolée sur une copie jetable et des ressources dégradées."""

import os, sys, tarfile, socket, time, json
from pathlib import Path
from scripts.autonomie27 import empreinte, mesurer, lire


def essai(p, mode):
    if mode not in ("temoin", "mono", "sans_cache"):
        raise ValueError(mode)
    if {n for _, n in socket.if_nameindex()} != {"lo"}:
        raise RuntimeError("réseau")
    if mode == "mono":
        os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    archive = p / "ressources.tar"
    h = empreinte(archive)
    if h != (p / "empreinte").read_text():
        raise ValueError("archive")
    d = p / "vierge"
    d.mkdir()
    with tarfile.open(archive) as tf:
        tf.extractall(d, filter="data")
    os.environ["ARCHIVE_27"] = "rejouer"
    erreurs = []
    for a in lire("reprise19.csv"):
        k = a["id"]
        root = d / k
        os.environ["PATH"] = (
            f"{root}/tool/node_modules/node-linux-x64/bin:{d}/cli/node_modules/.bin:/usr/bin:/bin"
        )
        if mode == "sans_cache":
            (root / "dependances/_cacache").rename(root / "hors_cache")
        t = time.monotonic()
        try:
            r = mesurer(root, a, essais_http=45)
            etat = "succès" if r["code"] == 0 else "échec de contrôle"
        except RuntimeError:
            f = root / (k + ".installation")
            if (
                mode != "sans_cache"
                or not f.exists()
                or "ENOTCACHED" not in f.read_text()
            ):
                raise
            etat = "ENOTCACHED"
        print(
            "DEGRADATION29 "
            + json.dumps(
                dict(
                    application=k,
                    mode=mode,
                    secondes=round(time.monotonic() - t, 3),
                    etat=etat,
                    processeurs=len(os.sched_getaffinity(0)),
                    sha256=h,
                )
            ),
            flush=True,
        )
        if etat != ("ENOTCACHED" if mode == "sans_cache" else "succès"):
            erreurs.append(k)
    if erreurs:
        raise RuntimeError(erreurs)


if __name__ == "__main__":
    essai(Path(sys.argv[1]), os.environ["MODE29"])
