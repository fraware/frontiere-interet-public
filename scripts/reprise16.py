"""Contrôle documentaire à distance. Aucun code des projets ne s'exécute."""

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse, quote
from hashlib import sha256, sha1
import json, subprocess, sys
from scripts.echantillons import lire, ecrire

FICHIERS = (
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "poetry.lock",
    "uv.lock",
    "Gemfile.lock",
    "composer.lock",
    "go.sum",
    "Cargo.lock",
    "Pipfile.lock",
    "requirements.txt",
    "pyproject.toml",
    "package.json",
    "Dockerfile",
    "README.md",
)


def recevoir(url, f):
    if not f.exists():
        p = f.with_suffix(f.suffix + ".tmp")
        if subprocess.run(
            ["curl", "-fsSL", "--max-time", "40", "--retry", "1", url, "-o", str(p)]
        ).returncode:
            return b""
        p.replace(f)
    return f.read_bytes()


def examiner(r, cache):
    i = r["id"]
    d = dict(
        id=i,
        lien=r["lien"],
        portee="lien non spécifique",
        source="",
        revision="",
        arbre_sha256="",
        guide_identique="",
        licence_fichier="",
        tests_reperes="",
        fichier="",
        empreinte="",
        verification="non vérifié",
    )
    if r["guide"]:
        b = recevoir(r["guide"], cache / (i + ".read"))
        d["guide_identique"] = int(bool(b) and sha256(b).hexdigest() == r["sha256"])
    u = urlparse(r["lien"].rstrip(";"))
    path = u.path.strip("/")
    if "/" not in path or "git" not in u.hostname:
        return d
    github = u.hostname == "github.com"
    proj = "/".join(path.split("/")[:2])
    url = (
        "https://api.github.com/repos/"
        + proj
        + "/git/trees/"
        + (r["revision"] or "HEAD")
        + "?recursive=1"
        if github
        else "https://"
        + u.hostname
        + "/api/v4/projects/"
        + quote(path, safe="")
        + "/repository/tree?per_page=100"
    )
    d.update(source=url, portee="arbre non obtenu")
    try:
        raw = recevoir(url, cache / i)
        t = json.loads(raw)
    except ValueError:
        return d
    if github:
        if (
            not isinstance(t, dict)
            or not t.get("tree")
            or t.get("truncated")
            or (r["revision"] and r["revision"] != t["sha"])
        ):
            return d
        d.update(portee="arbre récursif", revision=t["sha"])
        entries = t["tree"]
    else:
        if not isinstance(t, list) or not t:
            return d
        d["portee"] = "racine seule"
        entries = t
    paths = {e["path"]: e for e in entries}
    d.update(
        arbre_sha256=sha256(raw).hexdigest(),
        licence_fichier=int(
            any(
                Path(p).stem.lower() in ("license", "licence", "copying") for p in paths
            )
        ),
        tests_reperes=int(
            any(
                set(p.lower().split("/")) & {"test", "tests", "spec", "__tests__"}
                for p in paths
            )
        ),
    )
    if not github:
        return d
    files = [
        p
        for p, e in paths.items()
        if e["type"] == "blob"
        and e.get("size", 0) < 5000000
        and Path(p).name in FICHIERS
    ]
    if not files:
        return d
    p = min(files, key=lambda p: (FICHIERS.index(Path(p).name), len(p), p))
    b = recevoir(
        "https://raw.githubusercontent.com/" + proj + "/" + t["sha"] + "/" + quote(p),
        cache / (i + ".piece"),
    )
    if not b:
        return d
    ident = sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()
    d.update(
        fichier=p,
        empreinte=sha256(b).hexdigest(),
        verification="objet concordant" if paths[p]["sha"] == ident else "divergence",
    )
    return d


if __name__ == "__main__":
    cache = Path(sys.argv[1])
    cache.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(5) as pool:
        ecrire(
            "reprise16.csv",
            list(pool.map(lambda r: examiner(r, cache), lire("reprises.csv"))),
        )
