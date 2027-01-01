"""Restaurer hors connexion à partir de tarballs identifiés par leur contenu."""

import base64, hashlib, json, os, platform, shutil, socket, subprocess, sys, tarfile
from pathlib import Path
from scripts.chronometre21 import mesurer
from scripts.echantillons import lire

REMPLACEMENTS = {
    "pg": (
        "8.23.1",
        "8.23.0",
        "Ip2EQCngowJLGOfCwkFhPXU7/ljlhn6Rxlmy4XYfL2Y+vyRM59+8uR2xqRWKdYmbXmxCFOAmKxBuSUCdF34qLg==",
    ),
    "typescript": (
        "4.6.4",
        "4.6.3",
        "yNIatDa5iaofVozS/uQJEl3JRWLKKGJKh6Yaiv0GLGSuhpFJe7P3SbHZ8/yjAHRQwKRoA6YZqlfjXWmVzoVSMw==",
    ),
}


def cle(s):
    algo, b = s.split("-", 1)
    if algo not in ("sha1", "sha512"):
        raise ValueError(algo)
    h = base64.b64decode(b, validate=True)
    if len(h) != hashlib.new(algo).digest_size:
        raise ValueError("taille")
    return algo, h.hex()


def controle(p, algo, h):
    with p.open("rb") as f:
        if hashlib.file_digest(f, algo).hexdigest() != h:
            raise ValueError(p)


def remplacer(root, n):
    old, v, b = REMPLACEMENTS[n]
    dest = root / "node_modules" / n
    if json.loads((dest / "package.json").read_text())["version"] != old:
        raise ValueError(n)
    p = root.parent.parent / (n + ".tgz")
    controle(p, *cle("sha512-" + b))
    # Préserver les dépendances imbriquées éventuelles.
    with tarfile.open(p) as t:
        t.extractall(root.parent / "nouveau", filter="data")
    tmp = root.parent / "nouveau/package"
    x = json.loads((tmp / "package.json").read_text())
    if (x["name"], x["version"]) != (n, v):
        raise ValueError(x["name"])
    if (dest / "node_modules").exists():
        (dest / "node_modules").rename(tmp / "node_modules")
    shutil.rmtree(dest)
    tmp.rename(dest)
    subprocess.run(
        [
            "node",
            "-e",
            f"if(require('./node_modules/{n}/package.json').version!=='{v}') process.exit(1); require('{n}')",
        ],
        cwd=root,
        check=True,
    )
    if n == "typescript":
        subprocess.run(
            [
                "node",
                "-e",
                "const ts=require('typescript'); if(!ts.transpile('let x:number=4').includes('4'))process.exit(1)",
            ],
            cwd=root,
            check=True,
        )


def essai(d, nom, *, systeme="/usr/bin:/bin", variantes=None, journal="OBS36"):
    if {n for _, n in socket.if_nameindex()} != {"lo"}:
        raise ValueError("réseau")
    arch = {"aarch64": "arm64", "x86_64": "x64"}[platform.machine()]
    r = d / "initial" / nom
    os.environ.pop("ARCHIVE_27", None)
    os.environ["PATH"] = (
        f"{r}/tool/node_modules/node-linux-{arch}/bin:{d}/cli/node_modules/.bin:{systeme}"
    )
    if (
        subprocess.check_output(["node", "-p", "process.arch"], text=True).strip()
        != arch
    ):
        raise ValueError(arch)
    (x,) = [x for x in lire("reprise19.csv") if x["id"] == nom]
    n = "typescript" if nom == "estime" else "pg"
    m = r / "miroir"
    m.mkdir()
    with tarfile.open(r / (nom + ".tgz")) as t:
        lock = json.load(t.extractfile(t.getnames()[0] + "/package-lock.json"))
    source = r / "dependances/_cacache/content-v2"
    for k, v in lock["packages"].items():
        if not k:
            continue
        algo, h = cle(v["integrity"])
        p = source / algo / h[:2] / h[2:4] / h[4:]
        if not p.exists():
            continue
        controle(p, algo, h)
        shutil.copyfile(p, m / (h + ".tgz"))
    shutil.rmtree(r / "dependances")

    def froid(root):
        if (root.parent / "npm-vierge").exists() or (root / "node_modules").exists():
            raise ValueError("cache")
        (root / ".npmrc").write_text("offline=true\naudit=false\n")
        p = root / "package-lock.json"
        a = json.loads(p.read_bytes())
        if a != lock:
            raise ValueError("verrou")
        trous = 0
        for k, v in a["packages"].items():
            if not k:
                continue
            algo, h = cle(v["integrity"])
            f = m / (h + ".tgz")
            if f.exists():
                controle(f, algo, h)
            else:
                trous += 1
            v["resolved"] = f.as_uri()
        p.write_text(json.dumps(a))
        print(
            "MIROIR36",
            nom,
            len(a["packages"]) - 1,
            trous,
            len(list(m.iterdir())),
            flush=True,
        )

    if variantes is None:
        variantes = {"origine": None, n: lambda root: remplacer(root, n)}
    for variante, installer in variantes.items():
        try:
            res = mesurer(
                r,
                x,
                essais_http=45,
                avant_installation=froid,
                apres_installation=installer,
            )
            print(
                "{} ".format(journal)
                + json.dumps(dict(architecture=arch, variante=variante, **res)),
                flush=True,
            )
            if res["code"]:
                raise RuntimeError(nom)
        except Exception:
            for phase in ("installation", "construction", "controle"):
                p = r / (nom + "." + phase)
                if p.exists():
                    print(p.read_text(errors="replace")[-950:])
            raise


if __name__ == "__main__":
    essai(Path(sys.argv[1]), sys.argv[2])
