"""Contrôle sans exécution des copies publiques des composants éprouvés."""

import json, tarfile, base64, hashlib, subprocess, re, sys
from pathlib import Path
from scripts.echantillons import lire, ecrire


def verifier(d):
    d.mkdir(exist_ok=True, parents=True)
    for x in lire("essais31.csv"):
        nom, v = x["paquet"].rsplit("@", 1)
        if not re.fullmatch(r"(@[a-z0-9._-]+/)?[a-z0-9._-]+", nom) or not re.fullmatch(
            r"[0-9]+\.[0-9]+\.[0-9]+", v
        ):
            raise ValueError(nom)
        u = f"https://registry.npmjs.org/{nom}/-/{nom.split('/')[-1]}-{v}.tgz"
        f = d / (x["paquet"].replace("/", "_") + ".tgz")
        if not f.exists():
            subprocess.run(
                [
                    "curl",
                    "-fsS",
                    "--max-time",
                    "35",
                    "--max-filesize",
                    "2000000",
                    u,
                    "-o",
                    str(f),
                ],
                check=True,
            )
        b = f.read_bytes()
        if (
            len(b) != int(x["octets"])
            or "sha512-" + base64.b64encode(hashlib.sha512(b).digest()).decode()
            != x["integrite"]
        ):
            raise ValueError(u)
        with tarfile.open(f) as t:
            (m,) = [
                m
                for m in t
                if m.name.count("/") == 1 and m.name.endswith("/package.json")
            ]
            if not m.isfile() or m.size > 1000000:
                raise ValueError(m.name)
            a = json.load(t.extractfile(m))
            if (a["name"], a["version"]) != (nom, v):
                raise ValueError(u)
        yield dict(
            paquet=x["paquet"],
            octets=len(b),
            sha256=hashlib.sha256(b).hexdigest(),
            source=u,
        )


if __name__ == "__main__":
    ecrire("paquets31.csv", list(verifier(Path(sys.argv[1]))))
