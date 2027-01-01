"""Reprises sur copies neuves sans registre accessible. Ne jamais publier ces verrous expérimentaux."""

import base64, hashlib, io, json, os, shutil, socket, subprocess, sys, tarfile, tempfile
from pathlib import Path
from scripts.autonomie27 import empreinte, mesurer, lire
from scripts.composants30 import paquets, verifier

NOMS = ["fast-deep-equal", "fast-json-stable-stringify"]
ALT = ["frontiere-util-strict", "fast-stable-stringify"]
URL = (
    "https://registry.npmjs.org/fast-stable-stringify/-/fast-stable-stringify-1.0.0.tgz"
)
B = "wpYMUmFu5f00Sm0cj2pfivpmawLZ0NKdviQ4w9zJeR8JVtOpOxHmLaJuj0vxvGqMJQWyP/COUkF75/57OKyRag=="


def integrite(p):
    return base64.b64encode(hashlib.sha512(p.read_bytes()).digest()).decode()


def charger(d):
    p = d / "b.tgz"
    subprocess.run(
        ["curl", "-fsS", "--retry", "2", "--max-time", "60", URL, "-o", str(p)],
        check=True,
    )
    if integrite(p) != B:
        raise ValueError("registre")
    # Adaptateur minimal de l’API native, sans dépendance de registre.
    with tarfile.open(d / "a.tgz", "w") as f:
        for nom, s in [
            (
                "package.json",
                json.dumps(dict(name=ALT[0], version="1.0.0", main="index.js")),
            ),
            ("index.js", "module.exports=require('node:util').isDeepStrictEqual;\n"),
        ]:
            ent = tarfile.TarInfo("package/" + nom)
            ent.size = len(s.encode())
            f.addfile(ent, io.BytesIO(s.encode()))


def essai(d, nom):
    if {n for _, n in socket.if_nameindex()} != {"lo"}:
        raise RuntimeError("interfaces réseau")
    arc = d / "ressources.tar"
    h = empreinte(arc)
    if h != (d / "empreinte").read_text() or integrite(d / "b.tgz") != B:
        raise ValueError("archive")
    source = d / "original"
    with tarfile.open(arc) as f:
        f.extractall(source, filter="data")
    (app,) = [x for x in lire("reprise19.csv") if x["id"] == nom]
    index = {"".join(x.parts[-3:]): x for x in paquets(source / nom)}
    os.environ["ARCHIVE_27"] = "rejouer"
    for mode, mask in [
        ("vide", 0),
        ("complet", 0),
        ("natif", 1),
        ("tiers", 2),
        ("deux", 3),
    ]:
        with tempfile.TemporaryDirectory(dir=d) as tmp:
            r = Path(tmp) / nom
            shutil.copytree(source / nom, r, symlinks=True)
            os.environ["PATH"] = (
                f"{r}/tool/node_modules/node-linux-x64/bin:{source}/cli/node_modules/.bin:/usr/bin:/bin"
            )
            if mode == "vide":
                shutil.rmtree(r / "dependances" / "_cacache")

            def avant(root):
                p = root / "package-lock.json"
                lock = json.loads(p.read_bytes())
                for i, k in enumerate(NOMS):
                    if not mask & (1 << i):
                        continue
                    x = lock["packages"]["node_modules/" + k]
                    cible = index[
                        base64.b64decode(x["integrity"].split("-", 1)[1]).hex()
                    ]
                    verifier(cible, r / cible)
                    (r / cible).unlink()
                    alt = d / ("ab"[i] + ".tgz")
                    x.update(
                        name=ALT[i],
                        version="1.0.0",
                        resolved=alt.as_uri(),
                        integrity="sha512-" + integrite(alt),
                    )
                    # Références de dépendance cohérentes avec le verrou de la copie.
                    for attr in lock["packages"].values():
                        deps = attr.get("dependencies", {})
                        if k in deps:
                            deps[k] = alt.as_uri()
                if mask:
                    p.write_text(json.dumps(lock))

            def apres(root):
                subprocess.run(
                    [
                        "node",
                        str(Path("scripts/compatibilite33.cjs").resolve()),
                        str(mask),
                    ],
                    check=True,
                    cwd=root,
                )

            try:
                res = mesurer(
                    r,
                    app,
                    essais_http=45,
                    avant_installation=avant,
                    apres_installation=apres,
                )
                if res["code"] or mode == "vide":
                    raise ValueError(res)
            except RuntimeError:
                log = (r / (nom + ".installation")).read_text(errors="replace")
                if mode != "vide" or "ENOTCACHED" not in log:
                    print(log[-700:])
                    raise
                res = dict(code="ENOTCACHED")
            print(
                "OBS33 "
                + json.dumps(dict(application=nom, ressources=h, mode=mode, **res)),
                flush=True,
            )


if __name__ == "__main__":
    d = Path(sys.argv[1]).resolve()
    if sys.argv[2:] == ["charger"]:
        charger(d)
    else:
        essai(d, os.environ["MODE33"])
