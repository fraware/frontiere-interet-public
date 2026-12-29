"""Restaurer les dépendances npm deux fois, sans scripts de cycle de vie."""

import json, subprocess, sys, hashlib, tempfile, shutil
from pathlib import Path
from scripts.echantillons import lire, ecrire


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def essayer(r, cache):
    k = r["id"]
    p = cache / k
    p.mkdir(parents=True, exist_ok=True)
    base = (
        r["source"]
        .split("/git/trees")[0]
        .replace("api.github.com/repos", "raw.githubusercontent.com")
        + "/"
        + r["revision"]
        + "/"
        + r["fichier"][: -len("package-lock.json")]
    )
    out = dict(
        id=k,
        base=base,
        verrou=r["empreinte"],
        manifeste="",
        declarations="",
        paquets="",
        arbre="",
        etat="fichier absent",
    )
    for name in ["package-lock.json", "package.json"]:
        if not (p / name).exists():
            if subprocess.call(
                ["curl", "-fsSL", "--max-time", "60", base + name, "-o", str(p / name)]
            ):
                return out
    if digest(p / "package-lock.json") != r["empreinte"]:
        raise ValueError(k)
    out["manifeste"] = digest(p / "package.json")
    entries = json.loads((p / "package-lock.json").read_text()).get("packages", {})
    items = [v for key, v in entries.items() if key]
    out["declarations"] = len(items)
    if not items or not all(
        x.get("resolved", "").startswith("https://registry.npmjs.org/")
        and x.get("integrity")
        for x in items
    ):
        out["etat"] = "hors protocole"
        return out
    trees = []
    for flag in ["--prefer-offline", "--offline"]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ["package-lock.json", "package.json"]:
                shutil.copyfile(p / name, root / name)
            try:
                run = subprocess.run(
                    [
                        "npm",
                        "ci",
                        "--ignore-scripts",
                        "--no-audit",
                        "--no-fund",
                        "--fetch-retries=1",
                        "--fetch-retry-mintimeout=300",
                        "--maxsockets=8",
                        "--cache",
                        str(cache.resolve() / "npm"),
                        flag,
                    ],
                    cwd=root,
                    timeout=140,
                    capture_output=True,
                )
            except subprocess.TimeoutExpired:
                out["etat"] = "délai dépassé " + flag
                return out
            if run.returncode:
                (p / "erreur").write_bytes(run.stderr)
                out["etat"] = "échec " + flag
                return out
            packages = json.loads(
                (root / "node_modules/.package-lock.json").read_text()
            )["packages"]
            if not packages or any(
                q not in entries
                or not v.get("integrity")
                or v["integrity"] != entries[q].get("integrity")
                or v["version"] != entries[q]["version"]
                for q, v in packages.items()
            ):
                raise ValueError(k)
            out["paquets"] = len(packages)
            trees.append(
                hashlib.sha256(
                    json.dumps(
                        sorted(
                            (q, v["version"], v["integrity"])
                            for q, v in packages.items()
                        )
                    ).encode()
                ).hexdigest()
            )
    out["arbre"] = trees[0]
    out["etat"] = "concordant" if trees[0] == trees[1] else "divergent"
    return out


if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor

    rows = [
        r for r in lire("reprise16.csv") if r["fichier"].endswith("package-lock.json")
    ]
    with ThreadPoolExecutor(3) as pool:
        ecrire(
            "environnements17.csv",
            list(pool.map(lambda r: essayer(r, Path(sys.argv[1])), rows)),
        )
