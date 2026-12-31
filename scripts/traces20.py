"""Chercher des révisions GitLab sur les fenêtres manquantes du panel gelé."""

from scripts.echantillons import lire, ecrire
import sys, hashlib, subprocess, json
from urllib.parse import urlparse, quote
from pathlib import Path
from datetime import date, timedelta, datetime, timezone
from concurrent.futures import ThreadPoolExecutor

URL = "https://beta.gouv.fr/api/v2.6/startups.json"


def get(f, u):
    if not f.exists():
        try:
            b = subprocess.check_output(
                ["curl", "-fsSL", "--max-time", "35", "--retry", "1", u]
            )
        except subprocess.CalledProcessError:
            return None
        f.write_bytes(b)
    return f.read_bytes()


def produire(p):
    p.mkdir(parents=True, exist_ok=True)
    raw = get(p / "beta", URL)
    ann = {x["id"]: x["attributes"] for x in json.loads(raw, strict=False)["data"]}

    def ligne(r):
        i = r["id"]
        a = ann[i]
        repo = a.get("repository") or ""
        url = urlparse(repo)
        row = dict(
            id=i,
            horizon=r["horizon"],
            debut=r["debut"],
            fin_exclue=r["fin_exclue"],
            fiche=r["fiche"],
            site=a.get("link") or "",
            stats=a.get("stats_url") or "",
            depot=repo,
            catalogue_sha256=hashlib.sha256(raw).hexdigest(),
            etat="sans dépôt",
            api="",
            date_revision="",
            preuve="",
            sha256="",
        )
        if not repo:
            return row
        if len(url.path.strip("/").split("/")) < 2 or url.hostname == "github.com":
            row["etat"] = "espace collectif"
            return row
        if url.hostname not in {
            "gitlab.com",
            "forge.apps.education.fr",
            "gitlab.adullact.net",
            "git.beta.francetravail.fr",
        }:
            raise ValueError(repo)
        fin = date.fromisoformat(r["fin_exclue"]) - timedelta(days=1)
        u = f"https://{url.hostname}/api/v4/projects/{quote(url.path.strip('/'),safe='')}/repository/commits?since={r['debut']}T00:00:00Z&until={fin}T23:59:59Z&per_page=1"
        row.update(api=u, etat="indisponible")
        b = get(p / (i + "." + r["horizon"]), u)
        if not b:
            return row
        row["sha256"] = hashlib.sha256(b).hexdigest()
        try:
            items = json.loads(b)
        except ValueError:
            return row
        if not isinstance(items, list):
            return row
        if not items:
            row["etat"] = "fenêtre vide"
            return row
        x = items[0]
        t = x["committed_date"]
        if not r["debut"] <= datetime.fromisoformat(t).astimezone(
            timezone.utc
        ).date().isoformat() < r["fin_exclue"] or not x["web_url"].endswith(x["id"]):
            raise ValueError(i)
        row.update(
            etat=(
                "dépôt partagé, attribution incertaine"
                if i == "gpl-connect"
                else "révision du dépôt lié"
            ),
            date_revision=t,
            preuve=x["web_url"],
        )
        return row

    with ThreadPoolExecutor(4) as pool:
        return list(
            pool.map(
                ligne,
                [
                    r
                    for r in lire("observation19.csv")
                    if r["etat"] == "dépôt indéterminé"
                ],
            )
        )


if __name__ == "__main__":
    ecrire("traces20.csv", produire(Path(sys.argv[1])))
