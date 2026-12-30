"""Qualifier séparément la trace archivée, le dépôt et la réponse publique à l'adresse annoncée."""

from scripts.echantillons import lire, ecrire
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib, subprocess, re, sys, html, json


def produire(p):
    p.mkdir(parents=True, exist_ok=True)
    d = {r["id"]: r for r in lire("traces20.csv")}

    def fetch(item):
        i, k = item
        u = d[i][k].split("#")[0].split("?")[0]
        row = dict(
            id=i,
            type=k,
            url=u,
            instant="",
            code="",
            destination="",
            titre="",
            empreinte="",
            constat="adresse absente",
        )
        if not u:
            return row
        f = p / hashlib.sha256(u.encode()).hexdigest()
        if not f.exists():
            x = subprocess.run(
                [
                    "curl",
                    "--proto",
                    "=https",
                    "--proto-redir",
                    "=https",
                    "--max-time",
                    "35",
                    "-sSL",
                    "--max-filesize",
                    "6000000",
                    "-w",
                    "%{response_code} %{url_effective}",
                    u,
                    "-o",
                    str(f) + ".bin",
                ],
                capture_output=True,
            )
            code, _, dest = x.stdout.decode().partition(" ")
            f.write_text(
                json.dumps(
                    [
                        datetime.now(timezone.utc).isoformat(),
                        x.returncode,
                        code,
                        dest.split("?")[0].split("#")[0],
                    ]
                )
            )
        t, err, c, v = json.loads(f.read_text())
        row.update(
            instant=t,
            code=c,
            destination=v,
            constat="lecture impossible" if err else "réponse hors succès",
        )
        if not err:
            b = Path(str(f) + ".bin").read_bytes()
            row["empreinte"] = hashlib.sha256(b).hexdigest()
            title = re.search(
                "<title[^>]*>(.*?)</title>", b.decode(errors="replace"), re.I | re.S
            )
            if title:
                row["titre"] = " ".join(html.unescape(title[1]).split())[:110]
            if c == "200":
                row["constat"] = (
                    "réponse 200 avec titre" if title else "réponse 200 sans titre"
                )
        return row

    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(fetch, [(i, k) for i in d for k in ("site", "stats")]))


if __name__ == "__main__":
    ecrire("services22.csv", produire(Path(sys.argv[1])))
