"""Rejeu sur machines jetables. Une archive, un processus et une base vierge par essai."""

import json, os, platform, sys, subprocess
from pathlib import Path
from scripts.chronometre21 import mesurer
from scripts.echantillons import lire


def run(p):
    p.mkdir(parents=True, exist_ok=True)
    if any(p.iterdir()):
        raise ValueError("dossier non vide")
    t = lire("reprise19.csv")
    failed = False
    for x in t:
        nom = x["id"]
        version = os.environ.get("REPRISE_NODE") or (
            "26.12.1" if nom.startswith("agrements") else "24.24.0"
        )
        if version not in {"24.24.0", "26.12.1"}:
            raise ValueError(version)
        root = p / nom
        root.mkdir()
        res = dict(
            machine=platform.node(),
            systeme=platform.release(),
            id=nom,
            archive=x["sha256"],
        )
        try:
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
                    str(root / (nom + ".tgz")),
                ],
                check=True,
            )
            for dest, pkg in [
                ("tool", "node-linux-x64@" + version),
                ("pg", "@embedded-postgres/linux-x64@18.7.0-beta.19"),
            ]:
                subprocess.run(
                    [
                        "npm",
                        "install",
                        "--prefix",
                        str(root / dest),
                        "--no-audit",
                        "--no-fund",
                        "--ignore-scripts",
                        pkg,
                    ],
                    check=True,
                )
            subprocess.run(
                [
                    "node",
                    str(
                        root
                        / "pg/node_modules/@embedded-postgres/linux-x64/scripts/hydrate-symlinks.js"
                    ),
                ],
                check=True,
            )
            old = os.environ["PATH"]
            try:
                os.environ["PATH"] = (
                    str(root / "tool/node_modules/node-linux-x64/bin") + ":" + old
                )
                for cmd in ["node", "npm"]:
                    res[cmd] = subprocess.check_output(
                        [cmd, "--version"], text=True
                    ).strip()
                if (
                    version == "24.24.0"
                    and nom.startswith("agrements")
                    and os.environ.get("VERIFIER_REFUS") == "1"
                ):
                    try:
                        mesurer(root, x, essais_http=45)
                    except RuntimeError:
                        log = (root / (nom + ".installation")).read_text()
                        if "EBADENGINE" not in log or "26.12.1" not in log:
                            raise
                        res.update(
                            code=0, controle_negatif="EBADENGINE", reconstruit=False
                        )
                    else:
                        raise ValueError("refus de version attendu")
                else:
                    res.update(mesurer(root, x, essais_http=45))
            finally:
                os.environ["PATH"] = old
        except (RuntimeError, ValueError, OSError, subprocess.CalledProcessError) as e:
            res.update(code="échec", erreur=str(e)[:250])
        print("MESURE24 " + json.dumps(res, ensure_ascii=False), flush=True)
        failed |= res["code"] != 0
    return int(failed)


if __name__ == "__main__":
    sys.exit(run(Path(sys.argv[1]).resolve()))
