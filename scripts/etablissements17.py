"""Contrôler chaque établissement cité, y compris les établissements secondaires."""

from scripts.echantillons import lire, ecrire
from pathlib import Path
import sys, json, time, subprocess
from concurrent.futures import ThreadPoolExecutor


def relever(n):
    u = "https://recherche-entreprises.api.gouv.fr/search?q=" + n
    f = d / n
    if not f.exists():
        try:
            b = subprocess.check_output(
                ["curl", "-fsSL", "--retry", "1", "--max-time", "40", u]
            )
            json.loads(b)
            f.write_bytes(b)
        except (ValueError, subprocess.CalledProcessError):
            return dict(siret=n, etat="requête à reprendre", source=u)
        finally:
            time.sleep(0.8)
    for x in json.loads(f.read_bytes())["results"]:
        if x["siren"] != n[:9]:
            continue
        for s in [x["siege"]] + (x.get("matching_etablissements") or []):
            if s.get("siret") == n:
                return dict(siret=n, etat=s["etat_administratif"], source=u)
    return dict(siret=n, etat="non retrouvé", source=u)


if __name__ == "__main__":
    d = Path(sys.argv[1])
    d.mkdir(parents=True, exist_ok=True)
    nums = {r["siret"] for r in lire("identites17.csv") if r["siret"]} | {
        "57645043100027",
        "43408539500938",
    }
    sieges = {r["siege"]: r["source"] for r in lire("registre17.csv") if r["siege"]}
    with ThreadPoolExecutor(4) as pool:
        ecrire(
            "etablissements17.csv",
            list(
                pool.map(
                    lambda n: (
                        dict(siret=n, etat="siège retrouvé", source=sieges[n])
                        if n in sieges
                        else relever(n)
                    ),
                    sorted(nums),
                )
            ),
        )
