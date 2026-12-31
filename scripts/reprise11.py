"""Contrôle documentaire des adresses de code. Aucun programme tiers lancé."""

import sqlite3, sys, re, subprocess, json
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from urllib.parse import urlparse
from scripts.echantillons import ecrire


def obtenir(url):
    p = subprocess.run(
        ["curl", "-fsSL", "--max-time", "20", "--proto", "=https", url],
        capture_output=True,
    )
    if p.returncode:
        raise ValueError(p.stderr.decode()[-85:].strip())
    return p.stdout


def controler(row):
    i, url = row
    r = dict(
        id=i,
        lien=url,
        etat="à contrôler",
        projet="",
        revision="",
        guide="",
        sha256="",
        installation="",
        tests="",
        licence="",
        archive="",
    )
    u = urlparse(url.rstrip("/;#"))
    path = "/".join(u.path.strip("/").split("/")[:2])
    try:
        if u.hostname != "github.com" or "/" not in path:
            data = obtenir("https://" + u.netloc + u.path)
            r.update(
                etat="page hors dépôt GitHub précis", sha256=sha256(data).hexdigest()
            )
            return r
        base = "https://api.github.com/repos/" + path
        d = json.loads(obtenir(base))
        r.update(
            projet=d["full_name"],
            archive=str(d["archived"]),
            licence=(d.get("license") or {}).get("spdx_id", ""),
        )
        sha = json.loads(obtenir(base + "/commits/" + d["default_branch"]))["sha"]
        r.update(revision=sha)
        guide = (
            "https://raw.githubusercontent.com/"
            + r["projet"]
            + "/"
            + sha
            + "/README.md"
        )
        data = obtenir(guide)
        txt = data.decode(errors="replace").lower()
        r.update(
            guide=guide,
            sha256=sha256(data).hexdigest(),
            etat="guide lu",
            installation=int(
                bool(re.search("install|getting started|démarrage|docker compose", txt))
            ),
            tests=int(bool(re.search(r"\btests?\b|pytest|jest|rspec", txt))),
        )
    except (KeyError, ValueError, TypeError):
        r["etat"] = "accès ou format à revoir"
    return r


if __name__ == "__main__":
    with sqlite3.connect(sys.argv[1]) as db, ThreadPoolExecutor(6) as pool:
        rows = list(
            pool.map(
                controler,
                db.execute(
                    "select id,depot_declare from repertoire where depot_declare is not null order by id"
                ),
            )
        )
        ecrire("reprises.csv", rows)


def seconde_lecture(r):
    if r["guide"] or "github.com/" not in r["lien"]:
        return r
    path = "/".join(urlparse(r["lien"].rstrip("/;#")).path.strip("/").split("/")[:2])
    if "/" not in path:
        return r
    for branch in ["main", "master", "HEAD"]:
        try:
            guide = (
                "https://raw.githubusercontent.com/"
                + path
                + "/"
                + branch
                + "/README.md"
            )
            data = obtenir(guide)
            txt = data.decode(errors="replace").lower()
            r.update(
                guide=guide,
                sha256=sha256(data).hexdigest(),
                etat="guide mobile lu",
                installation=int(
                    bool(
                        re.search(
                            "install|getting started|démarrage|docker compose", txt
                        )
                    )
                ),
                tests=int(bool(re.search(r"\btests?\b|pytest|jest|rspec", txt))),
            )
            break
        except ValueError:
            continue
    return r


if __name__ == "__main__":
    with ThreadPoolExecutor(5) as pool:
        ecrire("reprises.csv", list(pool.map(seconde_lecture, rows)))
