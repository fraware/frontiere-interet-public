"""Essais appariés dans un espace réseau isolé, sans toucher aux sources originales."""

import base64, hashlib, json, os, shutil, socket, subprocess, sys, tarfile, tempfile
from pathlib import Path
from scripts.autonomie27 import empreinte, mesurer, lire
from scripts.composants30 import paquets, verifier

VERSIONS = {
    "fast-deep-equal": (
        "3.1.3",
        "3.1.5",
        "FtbypQDYF6ec2oKHa0VSv9i/6OLyorn5YhL0q72e4VVu8Inec6UaCbRBhvEVluXXr6JO3Y/612ajh9VnS1N2wQ==",
    ),
    "fast-json-stable-stringify": (
        "2.1.0",
        "2.0.0",
        "eIgZvM9C3P05kg0qxfqaVU6Tma4QedCPIByQOcemV0vju8ot3cS2DpHi4m2G2JvbSMI152rjfLX0p1pkSdyPlQ==",
    ),
}


def charger(d, reseau):
    for k, (_, v, h) in VERSIONS.items():
        p = d / (k + ".tgz")
        if reseau:
            subprocess.run(
                [
                    "curl",
                    "-fsS",
                    "--max-time",
                    "60",
                    "--retry",
                    "2",
                    f"https://registry.npmjs.org/{k}/-/{k}-{v}.tgz",
                    "-o",
                    str(p),
                ],
                check=True,
            )
        if hashlib.sha512(p.read_bytes()).digest() != base64.b64decode(h):
            raise ValueError(k)


def essai(d, nom, barriere=None):
    if {n for _, n in socket.if_nameindex()} != {"lo"}:
        raise RuntimeError("réseau")
    charger(d, False)
    arc = d / "ressources.tar"
    sha = empreinte(arc)
    if sha != (d / "empreinte").read_text():
        raise ValueError("archive")
    source = d / "original"
    if barriere is None:
        source.mkdir()
        with tarfile.open(arc) as f:
            f.extractall(source, filter="data")
    if nom == "ensemble":
        from multiprocessing import get_context

        ctx = get_context("spawn")
        verrou = ctx.Barrier(3, timeout=120)
        enfants = [
            ctx.Process(target=essai, args=(d, r["id"], verrou))
            for r in lire("reprise19.csv")
        ]
        if len(enfants) != 3:
            raise ValueError("cohorte")
        for p in enfants:
            p.start()
        for p in enfants:
            p.join()
        if any(p.exitcode for p in enfants):
            raise RuntimeError("essai commun")
        return
    (app,) = [a for a in lire("reprise19.csv") if a["id"] == nom]
    objets = paquets(source / nom)
    index = {"".join(p.parts[-3:]): p for p in objets}
    os.environ["ARCHIVE_27"] = "rejouer"
    for mode, retraits, remplacements in [
        ("temoin", 0, 0),
        ("rupture_A", 1, 0),
        ("rupture_B", 2, 0),
        ("rupture_AB", 3, 0),
        ("version_A", 1, 1),
        ("version_B", 2, 2),
        ("versions_AB", 3, 3),
    ]:
        if barriere is not None and mode != "rupture_AB":
            continue
        intervalle = {}
        with tempfile.TemporaryDirectory(dir=d) as tmp:
            r = Path(tmp) / nom
            shutil.copytree(source / nom, r, symlinks=True)
            os.environ["PATH"] = (
                f"{r}/tool/node_modules/node-linux-x64/bin:{source}/cli/node_modules/.bin:/usr/bin:/bin"
            )
            versions = []

            def avant(root):
                p = root / "package-lock.json"
                lock = json.loads(p.read_bytes())
                for i, (k, (a, b, h)) in enumerate(VERSIONS.items()):
                    x = lock["packages"]["node_modules/" + k]
                    if x["version"] != a:
                        raise ValueError(k)
                    if retraits & (1 << i):
                        cible = index[
                            base64.b64decode(x["integrity"].split("-", 1)[1]).hex()
                        ]
                        verifier(cible, r / cible)
                        (r / cible).unlink()
                    if remplacements & (1 << i):
                        x.update(
                            version=b,
                            resolved=(d / (k + ".tgz")).as_uri(),
                            integrity="sha512-" + h,
                        )
                    versions.append(x["version"])
                if barriere is not None:
                    import time

                    barriere.wait()
                    intervalle["debut_ns"] = time.monotonic_ns()
                if remplacements:
                    p.write_text(json.dumps(lock))

            def apres(root):
                subprocess.run(
                    [
                        "node",
                        str(Path("scripts/compatibilite32.cjs").resolve()),
                        *versions,
                    ],
                    cwd=root,
                    check=True,
                )

            try:
                resultat = mesurer(
                    r,
                    app,
                    essais_http=45,
                    avant_installation=avant,
                    apres_installation=apres,
                )
                if resultat["code"]:
                    raise RuntimeError(resultat)
            except RuntimeError:
                log = r / (nom + ".installation")
                if (
                    not mode.startswith("rupture")
                    or not log.exists()
                    or "ENOTCACHED" not in log.read_text(errors="replace")
                ):
                    raise
                if barriere is not None:
                    import time

                    intervalle["fin_ns"] = time.monotonic_ns()
                resultat = {"code": "ENOTCACHED", **intervalle}
            print(
                "OBS32 "
                + json.dumps(
                    dict(
                        application=nom,
                        archive_ressources=sha,
                        mode=mode,
                        versions=versions,
                        **resultat,
                    )
                ),
                flush=True,
            )


if __name__ == "__main__":
    d = Path(sys.argv[1]).resolve()
    if len(sys.argv) == 3 and sys.argv[2] == "charger":
        charger(d, True)
    else:
        essai(d, os.environ["MODE32"])
