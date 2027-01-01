"""Reconstituer les outils et le pilote depuis des archives dans une machine isolée."""

from pathlib import Path
import json, os, shutil, socket, subprocess, sys, tarfile, time, platform
from collections import Counter
from scripts.autonomie36 import essai, cle, controle
from scripts.echantillons import lire


def paquets(arch):
    return [
        x
        for x in lire("outils37.csv")
        if x["nom"].endswith(arch) or x["nom"] in ("npm", "postgres")
    ]


def archive(d, x):
    return d / "stocks" / x["source"].split("/")[-1]


def preparer(d, arch):
    (d / "stocks").mkdir()
    for x in paquets(arch):
        f = archive(d, x)
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "2",
                "--max-time",
                "180",
                x["source"],
                "-o",
                str(f),
            ],
            check=True,
        )
        controle(f, *cle(x["integrite"]))
    for r in lire("reprise19.csv"):
        p = d / "initial" / r["id"]
        for k in ("tool", "pg"):
            shutil.rmtree(p / k)
    shutil.rmtree(d / "cli")


def deplier(d, arch, n, v, dest):
    (x,) = [x for x in paquets(arch) if x["nom"] == n and x["version"] == v]
    p = archive(d, x)
    controle(p, *cle(x["integrite"]))
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(p) as tf:
        tf.extractall(dest.parent, filter="data")
    (dest.parent / "package").rename(dest)
    meta = json.loads((dest / "package.json").read_text())
    if (meta["name"], meta["version"]) != (n, v):
        raise ValueError(n)


def reconstruire(d, arch):
    if {n for _, n in socket.if_nameindex()} != {"lo"}:
        raise ValueError("réseau")
    systeme = d / "base37"
    systeme.mkdir()
    for (
        exe
    ) in "bash sh env dirname basename readlink cat grep mktemp mkdir rm cp mv sed awk head tail tr sort wc cut chmod ln uname getconf ldd curl python python3 find xargs git date touch expr sleep which printf true ls realpath".split():
        p = shutil.which(exe)
        if p:
            (systeme / exe).symlink_to(p)
    os.environ["PATH"] = str(systeme)
    for k in ["node", "npm", "postgres", "pg_ctl", "initdb", "psql"]:
        if shutil.which(k):
            raise ValueError(k)
    debut = time.monotonic()
    cli = d / "cli/node_modules"
    deplier(d, arch, "npm", "11.21.3", cli / "npm")
    (cli / ".bin").mkdir()
    (cli / ".bin/npm").symlink_to(cli / "npm/bin/npm-cli.js")
    for r in lire("reprise19.csv"):
        nom = r["id"]
        p = d / "initial" / nom
        if any((p / k).exists() for k in ("tool", "pg", "miroir")):
            raise ValueError(nom)
        t = time.monotonic()
        v = "26.12.1" if nom.startswith("agrements") else "24.24.0"
        n = "node-linux-" + arch
        node = p / "tool/node_modules" / n
        deplier(d, arch, n, v, node)
        pg = "@embedded-postgres/linux-" + arch
        b = p / "pg/node_modules" / pg
        deplier(d, arch, pg, "18.7.0-beta.19", b)
        os.environ["PATH"] = f"{node}/bin:{cli}/.bin:{systeme}"
        subprocess.run(["node", str(b / "scripts/hydrate-symlinks.js")], check=True)
        versions = [
            subprocess.check_output([cmd, "--version"], text=True).strip()
            for cmd in ["node", "npm", str(b / "native/bin/postgres")]
        ]
        if versions[:2] != ["v" + v, "11.21.3"] or "18.7" not in versions[2]:
            raise ValueError(versions)
        print(
            "OUTIL37 "
            + json.dumps(
                dict(id=nom, versions=versions, secondes=round(time.monotonic() - t, 3))
            ),
            flush=True,
        )
    print("DUREE37", arch, round(time.monotonic() - debut, 3), flush=True)

    def substituer(root):
        modules = root / "node_modules"
        if len(list(modules.rglob("pg/package.json"))) != 1:
            raise ValueError("copies pg")
        shutil.rmtree(modules / "pg")
        deplier(d, arch, "postgres", "3.4.7", modules / "postgres")
        (modules / "pg").mkdir()
        shutil.copyfile("scripts/pilote37.cjs", modules / "pg/index.js")
        (modules / "pg/package.json").write_text(
            json.dumps({"name": "pg", "main": "index.js", "version": "0.0.0-local"})
        )
        mocha = root / ".mocharc.json"
        opts = json.loads(mocha.read_text())
        if "require" in opts:
            raise ValueError("Préchargement déjà défini")
        opts["require"] = ["./node_modules/pg/index.js"]
        mocha.write_text(json.dumps(opts))
        (root / "pilotage37.log").symlink_to(d / "requêtes37")

    echecs = []
    for x in lire("reprise19.csv"):
        nom = x["id"]
        variantes = {"origine": None}
        if nom.startswith("agrements"):
            variantes["postgres.js"] = substituer
        try:
            essai(d, nom, systeme=systeme, variantes=variantes, journal="OBS37")
        except Exception as exc:
            echecs.append((nom, str(exc)))
            f = d / "initial" / nom / (nom + ".controle")
            if f.is_file():
                lines = f.read_text(errors="replace").splitlines()
                for i, l in enumerate(lines):
                    if " failing" in l or "Error:" in l:
                        print("\n".join(lines[i : i + 15])[:1600])
                        break
        finally:
            if nom.startswith("agrements") and (d / "requêtes37").exists():
                compte = Counter((d / "requêtes37").read_text().splitlines())
                print("SQL37 " + json.dumps(compte), flush=True)
        if nom.startswith("agrements") and not (d / "requêtes37").is_file():
            echecs.append((nom, "pilote non exécuté"))
    if echecs:
        raise RuntimeError(echecs)


if __name__ == "__main__":
    arch = {"aarch64": "arm64", "x86_64": "x64"}[platform.machine()]
    {"stock": preparer, "reprise": reconstruire}[sys.argv[1]](Path(sys.argv[2]), arch)
