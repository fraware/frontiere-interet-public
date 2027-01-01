"""Rejeu sur installation neuve, quatre substitutions après npm ci, réseau isolé."""

from pathlib import Path
import json, os, platform, shutil, socket, sys, subprocess
from scripts.chronometre21 import mesurer
from scripts.echantillons import lire


def adapter(root):
    versions = {x["nom"]: x["version"] for x in lire("communs32.csv")}
    c = {}
    for n in ("path-parse", "ms", "fast-deep-equal", "fast-json-stable-stringify"):
        c[n] = []
        for p in root.glob("node_modules/**/" + n + "/package.json"):
            if (
                p.parent.parent.name != "node_modules"
                or p.is_symlink()
                or not p.resolve().is_relative_to(root.resolve())
            ):
                continue
            x = json.loads(p.read_bytes())
            if (x.get("name"), x.get("version")) != (n, versions[n]):
                continue
            main = (p.parent / x.get("main", "index.js")).resolve()
            if not main.suffix:
                main = main.with_suffix(".js")
            if main.parent != p.parent.resolve() or not main.is_file():
                raise ValueError(n)
            shutil.copyfile("scripts/adaptateurs35.cjs", p.parent / "adaptateurs35.cjs")
            main.write_text(f"module.exports=require('./adaptateurs35.cjs')['{n}'];\n")
            c[n].append(str(p.parent.relative_to(root)))
        if not c[n]:
            raise ValueError(n)
    subprocess.run(
        ["node", str(Path("scripts/contrat35.cjs").resolve()), json.dumps(c)],
        cwd=root,
        check=True,
    )
    print("SUB35 " + json.dumps(c), flush=True)


def essai(d, nom):
    if {n for _, n in socket.if_nameindex()} != {"lo"}:
        raise ValueError("réseau")
    arch = {"aarch64": "arm64", "x86_64": "x64"}[platform.machine()]
    r = d / "initial" / nom
    os.environ.update(
        ARCHIVE_27="rejouer",
        PATH=f"{r}/tool/node_modules/node-linux-{arch}/bin:{d}/cli/node_modules/.bin:/usr/bin:/bin",
    )
    if (
        subprocess.check_output(["node", "-p", "process.arch"], text=True).strip()
        != arch
    ):
        raise ValueError("architecture")
    (x,) = [x for x in lire("reprise19.csv") if x["id"] == nom]
    res = mesurer(r, x, essais_http=45, apres_installation=adapter)
    print("OBS35 " + json.dumps(dict(architecture=arch, **res)), flush=True)
    if res["code"]:
        raise RuntimeError(nom)


if __name__ == "__main__":
    essai(Path(sys.argv[1]), sys.argv[2])
