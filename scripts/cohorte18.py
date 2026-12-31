"""Conserver tous les entrants, y compris les services sans dépôt repérable."""

from scripts.activite17 import mois, obtenir
from scripts.echantillons import ecrire, lire
from datetime import date, timedelta
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess, sys
import re, hashlib


def suivre(r):
    i = r["id"]
    page = cache / (i + ".html")
    if not page.exists():
        subprocess.run(["curl", "-fsSL", r["fiche"], "-o", str(page)], check=True)
    liens = {
        x.lower()
        for x in re.findall(
            r'href="https://github.com/([\w.-]+/[\w.-]+)', page.read_text()
        )
        if not x.startswith("orgs/")
    } - {"betagouv/beta.gouv.fr", "etalab/licence-ouverte"}
    repo = next(iter(liens)) if len(liens) == 1 else ""
    rows = []
    for h in (3, 6, 12, 24):
        fin = mois(date.fromisoformat(r["construction"]), h)
        debut = fin - timedelta(days=90)
        url = preuve = t = ""
        etat = "dépôt indéterminé"
        if fin > date(2026, 12, 28):
            etat = "immature"
        elif repo:
            url = f"https://api.github.com/repos/{repo}/commits?since={debut}T00:00:00Z&until={fin-timedelta(days=1)}T23:59:59Z&per_page=1"
            try:
                obs = obtenir(cache / f"{i}.h{h}", url)
                if not isinstance(obs, list):
                    raise ValueError(i)
                etat = "aucune révision"
                if obs:
                    t = obs[0]["commit"]["committer"]["date"]
                    if not str(debut) <= t[:10] < str(fin):
                        raise ValueError(i)
                    preuve = obs[0]["html_url"]
                    etat = "révision"
            except subprocess.CalledProcessError:
                etat = "indisponible"
        rows.append(
            dict(
                id=i,
                fiche=r["fiche"],
                sha256=hashlib.sha256(page.read_bytes()).hexdigest(),
                depot=repo,
                horizon=h,
                debut=debut,
                fin_exclue=fin,
                etat=etat,
                date_revision=t,
                preuve=preuve,
                source=url,
            )
        )
    return rows


if __name__ == "__main__":
    cache = Path(sys.argv[1])
    cache.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        ecrire(
            "cohorte18.csv",
            [x for rows in pool.map(suivre, lire("cohorte.csv")) for x in rows],
        )
