"""Chercher un témoin daté par intervalle, sur la branche par défaut."""

from scripts.echantillons import lire, ecrire
from pathlib import Path
from datetime import date, timedelta
from calendar import monthrange
from concurrent.futures import ThreadPoolExecutor
import json, sys, subprocess


def mois(d, n):
    y, m = divmod(d.year * 12 + d.month - 1 + n, 12)
    return date(y, m + 1, min(d.day, monthrange(y, m + 1)[1]))


def obtenir(p, u):
    if not p.exists():
        raw = subprocess.check_output(
            ["curl", "-fsSL", "--max-time", "60", "--retry", "2", u]
        )
        json.loads(raw)
        p.write_bytes(raw)
    return json.loads(p.read_bytes())


def mesurer(cache, r):
    nom = r["id"]
    projet = r["source"].split("github.com/")[1].split("/commit/")[0]
    api = "https://api.github.com/repos/" + projet + "/"
    d = date.fromisoformat(
        next(x["construction"] for x in lire("apres365.csv") if x["id"] == nom)
    )
    lignes = []
    for h in [3, 6, 12, 24] + list(range(101, 113)):
        if h < 100:
            fin = mois(d, h)
            debut = fin - timedelta(days=90)
            key = "M" + str(h)
        else:
            debut = date(2026, h - 100, 1)
            fin = min(mois(debut, 1), date(2026, 12, 28))
            key = str(debut)[:7]
        if fin > date(2026, 12, 28):
            continue
        u = (
            api
            + "commits?since="
            + str(debut)
            + "T00:00:00Z&until="
            + str(fin)
            + "T00:00:00Z&per_page=1"
        )
        obs = obtenir(cache / (nom + "." + key), u)
        if obs and obs[0]["commit"]["committer"]["date"][:10] == str(fin):
            u = u.replace(
                str(fin) + "T00:00:00Z", str(fin - timedelta(days=1)) + "T23:59:59Z"
            )
            obs = obtenir(cache / (nom + "." + key + ".bis"), u)
        t = obs[0]["commit"]["committer"]["date"] if obs else ""
        if t and not str(debut) <= t[:10] < str(fin):
            raise ValueError(nom)
        lignes.append(
            dict(
                id=nom,
                fenetre=key,
                debut=debut,
                fin_exclue=fin,
                date_revision=t,
                revision=obs[0]["html_url"] if obs else "",
                source=u,
            )
        )
    events = obtenir(cache / (nom + ".deployments"), api + "deployments?per_page=100")
    row = dict(
        id=nom,
        source=api + "deployments?per_page=100",
        entrees=len(events),
        environnement="",
        date="",
        statut="",
        preuve="",
    )
    if events:
        event = events[0]
        etats = obtenir(cache / (nom + ".status0"), event["statuses_url"])
        if etats:
            x = etats[0]
            row.update(
                environnement=event["environment"],
                date=x["created_at"],
                statut=x["state"],
                preuve=x["url"],
            )
    return lignes, row


if __name__ == "__main__":
    p = Path(sys.argv[1])
    p.mkdir(exist_ok=True, parents=True)
    rows = [
        r
        for r in lire("traces16.csv")
        if r["trace_attribuable_apres_seuil"] == "oui" and "/commit/" in r["source"]
    ]
    with ThreadPoolExecutor(4) as pool:
        obs = list(pool.map(lambda r: mesurer(p, r), rows))
    ecrire("activite17.csv", [x for t, _ in obs for x in t])
    ecrire("deploiements17.csv", [x for _, x in obs])
