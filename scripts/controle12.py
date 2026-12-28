"""Contrôler le contenu servi ou local à partir du catalogue statique."""

import json, sys, subprocess
from hashlib import sha256
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor


def verifier(root):
    def lire(path):
        if root.startswith("https://"):
            return subprocess.check_output(
                [
                    "curl",
                    "-fsSL",
                    "--max-time",
                    "60",
                    "--retry",
                    "1",
                    root.rstrip("/") + "/" + path,
                ]
            )
        return (Path(root) / path).read_bytes()

    for version, n in [("v1", 11), ("v2", 10)]:
        idx = json.loads(lire(version + "/index.json"))
        if len(idx) != n:
            raise ValueError(version)

        def controle(k):
            e = idx[k]
            if e["fichier"] != k + ".json":
                raise ValueError(k)
            data = lire(version + "/" + e["fichier"])
            rows = json.loads(data)
            if (
                sha256(data).hexdigest() != e["sha256"]
                or len(rows) != e["lignes"]
                or any(list(r) != e["champs"] for r in rows)
            ):
                raise ValueError(k)
            if k == "veille" and (
                len(rows) != len({r["id"] for r in rows})
                or max(r["date"] for r in rows) > e["fin"]
            ):
                raise ValueError(k)

        with ThreadPoolExecutor(4) as pool:
            list(pool.map(controle, idx))
        print(version, n, "collections vérifiées", flush=True)


if __name__ == "__main__":
    verifier(sys.argv[1])
