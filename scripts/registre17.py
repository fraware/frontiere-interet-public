"""Comparer les numéros aux résultats officiels, sans publier d'adresse de personne physique."""

from scripts.echantillons import lire, ecrire
from pathlib import Path
import sys, json, time, subprocess
from hashlib import sha256
from concurrent.futures import ThreadPoolExecutor


def verifier(d, n):
    url = "https://recherche-entreprises.api.gouv.fr/search?q=" + n
    f = d / n
    if not f.exists():
        raw = subprocess.check_output(
            ["curl", "-fsSL", "--retry", "2", "--max-time", "60", url]
        )
        json.loads(raw)
        f.write_bytes(raw)
        time.sleep(1)
    b = f.read_bytes()
    t = [x for x in json.loads(b)["results"] if x["siren"] == n]
    r = dict(
        siren=n,
        correspondance="non retrouvée",
        denomination="",
        siege="",
        source=url,
        sha256=sha256(b).hexdigest(),
    )
    if len(t) == 1:
        x = t[0]
        r.update(
            correspondance="SIREN retrouvé",
            denomination=x.get("nom_raison_sociale") or "",
            siege=x["siege"].get("siret") or "",
        )
    return r


if __name__ == "__main__":
    d = Path(sys.argv[1])
    d.mkdir(parents=True, exist_ok=True)
    nums = {r["siren"] for r in lire("identites17.csv") if r["siren"]} | {
        "576450431",
        "434085395",
    }
    with ThreadPoolExecutor(3) as pool:
        ecrire("registre17.csv", list(pool.map(lambda n: verifier(d, n), sorted(nums))))
