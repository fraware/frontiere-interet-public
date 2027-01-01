"""Transformer le cache source en distribution de tarballs sans index npm."""

import base64, hashlib, json, os, shutil, socket, sys, tarfile, tempfile
from pathlib import Path
from scripts.autonomie27 import empreinte, mesurer, lire


def preparer(p):
    seen = set()
    with tarfile.open(p / "ressources.tar", "x") as out:
        out.add(p / "cli", "cli")
        for x in lire("reprise19.csv"):
            k = x["id"]
            d = p / "initial" / k
            for name in ("tool", "pg", k + ".tgz"):
                out.add(d / name, k + "/" + name)
            for f in (d / "dependances/_cacache/content-v2").glob("*/*/*/*"):
                algo = f.parts[-4]
                h = "".join(f.parts[-3:])
                if h in seen:
                    continue
                with f.open("rb") as stream:
                    if stream.read(2) != b"\x1f\x8b":
                        continue
                    stream.seek(0)
                    if hashlib.file_digest(stream, algo).hexdigest() != h:
                        raise ValueError(h)
                if tarfile.is_tarfile(f):
                    out.add(f, "paquets/" + h + ".tgz")
                    seen.add(h)
    if not seen:
        raise ValueError("aucun paquet")
    (p / "empreinte").write_text(empreinte(p / "ressources.tar"))
    print("Paquets distincts", len(seen))


def convertir(p, d):
    lock = json.loads(p.read_bytes())
    absents = []
    total = 0
    for name, val in lock["packages"].items():
        if not val.get("resolved", "").startswith(("https:", "http:")):
            continue
        algo, b = val["integrity"].split("-", 1)
        h = base64.b64decode(b, validate=True).hex()
        if len(h) != 2 * hashlib.new(algo).digest_size:
            raise ValueError(name)
        f = d / (h + ".tgz")
        if not f.exists():
            absents.append(name)
        val["resolved"] = f.as_uri()
        total += 1
    if not total:
        raise ValueError("verrou vide")
    p.write_text(json.dumps(lock))
    return total, absents


def essai(d, nom):
    if {n for _, n in socket.if_nameindex()} != {"lo"}:
        raise RuntimeError("interfaces")
    arc = d / "ressources.tar"
    h = empreinte(arc)
    if h != (d / "empreinte").read_text():
        raise ValueError("archive")
    source = d / "original"
    with tarfile.open(arc) as f:
        if any("_cacache" in Path(m.name).parts for m in f):
            raise ValueError("cache")
        f.extractall(source, filter="data")
    (app,) = [x for x in lire("reprise19.csv") if x["id"] == nom]
    os.environ["ARCHIVE_27"] = "rejouer"
    for mode in ("vide", "paquets"):
        with tempfile.TemporaryDirectory(dir=d) as tmp:
            r = Path(tmp) / nom
            shutil.copytree(source / nom, r, symlinks=True)
            (r / "dependances").mkdir()
            os.environ["PATH"] = (
                f"{r}/tool/node_modules/node-linux-x64/bin:{source}/cli/node_modules/.bin:/usr/bin:/bin"
            )
            stats = {}
            missing = []

            def avant(root):
                if (
                    any((r / "dependances").iterdir())
                    or (root / "node_modules").exists()
                ):
                    raise ValueError("état initial")
                if mode == "paquets":
                    total, absents = convertir(
                        root / "package-lock.json", source / "paquets"
                    )
                    missing.extend(absents)
                    stats.update(references=total, absentes=len(absents))

            def apres(root):
                if any((root / k).exists() for k in missing):
                    raise ValueError("origine inconnue")
                stats["installes"] = len(
                    list(root.glob("node_modules/**/package.json"))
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
                    print(log[-900:])
                    raise
                res = dict(code="ENOTCACHED")
            print(
                "OBS34 "
                + json.dumps(
                    dict(application=nom, ressources=h, mode=mode, **stats, **res)
                ),
                flush=True,
            )


if __name__ == "__main__":
    if sys.argv[1] == "preparer":
        preparer(Path(sys.argv[2]).resolve())
    else:
        essai(Path(sys.argv[1]).resolve(), os.environ["MODE34"])
