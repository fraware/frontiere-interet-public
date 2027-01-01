"""Contrats locaux de fonctions. Lecture de dix tarballs npm épinglés."""

import hashlib, base64, subprocess, tarfile, tempfile, sys, json
from pathlib import Path
from scripts.echantillons import lire, ecrire

NOMS = "escape-string-regexp has-flag path-exists path-parse path-key ms fast-deep-equal fast-json-stable-stringify shebang-regex xtend".split()


def verifier(d):
    with tempfile.TemporaryDirectory() as t:
        for x in lire("communs32.csv"):
            n = x["nom"]
            if n not in NOMS:
                continue
            f = d / (n + ".tgz")
            if not f.exists():
                subprocess.run(
                    [
                        "curl",
                        "-fsSL",
                        "--max-time",
                        "35",
                        x["source"] + "/-/" + n + "-" + x["version"] + ".tgz",
                        "-o",
                        str(f),
                    ],
                    check=True,
                )
            if (
                "sha512-"
                + base64.b64encode(hashlib.sha512(f.read_bytes()).digest()).decode()
                != x["empreinte"]
            ):
                raise ValueError(n)
            with tarfile.open(f) as a:
                a.extractall(Path(t) / n, filter="data")
            m = json.loads((Path(t) / n / "package/package.json").read_bytes())
            if (m["name"], m["version"]) != (n, x["version"]):
                raise ValueError(m["name"])
        rows = json.loads(
            subprocess.check_output(["node", "scripts/familles34.cjs", t])
        )
        if sorted(r["nom"] for r in rows) != sorted(NOMS):
            raise ValueError("familles")
        return rows


if __name__ == "__main__":
    ecrire("familles34.csv", verifier(Path(sys.argv[1])))
