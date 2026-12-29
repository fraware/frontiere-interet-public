"""Rechercher les captures proches de chaque fenêtre de suivi, sans présumer du déploiement."""

from scripts.echantillons import lire, ecrire
from pathlib import Path
import json, sys, hashlib, subprocess
from urllib.parse import urlencode, urlparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta


def produire(p):
    def chercher(r):
        nom = r["id"]
        site = r["site"].split("?")[0]
        debut = r["debut"]
        fin = r["fin_exclue"]
        o = dict(
            id=nom,
            horizon=r["horizon"],
            debut=debut,
            fin_exclue=fin,
            site=site,
            requete="",
            sha256="",
            capture="",
            etat="sans site",
        )
        if not site:
            return o
        cible = date.fromisoformat(fin) - timedelta(days=45)
        url = "https://archive.org/wayback/available?" + urlencode(
            dict(url=site, timestamp=cible.strftime("%Y%m%d"))
        )
        f = p / hashlib.sha256(url.encode()).hexdigest()
        o.update(requete=url, etat="requête indisponible")
        if not f.exists() and subprocess.call(
            ["curl", "-fsSL", "--max-time", "20", url, "-o", str(f)]
        ):
            return o
        b = f.read_bytes()
        o.update(sha256=hashlib.sha256(b).hexdigest())
        try:
            a = json.loads(b)["archived_snapshots"].get("closest")
        except (ValueError, KeyError):
            return o
        if not a:
            o.update(etat="aucun résultat")
            return o
        o.update(capture=a["url"], etat="hors fenêtre ou adresse différente")
        if (
            a["available"]
            and str(a["status"]) == "200"
            and debut.replace("-", "") <= a["timestamp"][:8] < fin.replace("-", "")
            and a["url"].split("/" + a["timestamp"] + "/")[-1].rstrip("/")
            == site.rstrip("/")
        ):
            o.update(etat="capture dans la fenêtre")
        return o

    with ThreadPoolExecutor(5) as pool:
        return list(pool.map(chercher, lire("traces20.csv")))


if __name__ == "__main__":
    ecrire("archives21.csv", produire(Path(sys.argv[1])))
