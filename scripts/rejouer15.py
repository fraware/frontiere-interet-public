"""Reconstituer les ressources vérifiables dans un dossier externe au dépôt."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import subprocess, sys
from scripts.echantillons import lire
from scripts.registre15 import charger, verifier, collecter, corpus, sorties
from scripts.controle15 import actes, technique, verifier_formulaires
from scripts.formulaires15 import construire
from scripts.attributions15 import publier
from scripts.preuves14 import controle


def comparer(f, rows):
    r = [{k: str(v) for k, v in x.items()} for x in rows]
    if r != lire(f + ".csv"):
        raise ValueError(f)


def recuperer(arg):
    url, p, h = arg
    if not url.startswith(
        (
            "https://www.boamp.fr/telechargements/FILES/PDF/",
            "https://raw.githubusercontent.com/",
        )
    ):
        raise ValueError(url)
    b = (
        p.read_bytes()
        if p.exists()
        else subprocess.check_output(
            ["curl", "-fsSL", "--max-time", "60", "--retry", "2", url]
        )
    )
    if sha256(b).hexdigest() != h:
        raise ValueError(p)
    if not p.exists():
        p.write_bytes(b)


def verifier_sources(rep, pdf, tech, reseau):
    ids = {r["id"] for r in corpus() + lire("suites15.csv") + lire("extension13.csv")}
    if reseau:
        collecter(rep, sorted(ids))
    data = charger(rep, ids)
    verifier(data)
    refs = {
        r["id"]: r["sha256"]
        for f in ("actes15", "pdf15", "sources14")
        for r in lire(f + ".csv")
    }
    pdf.mkdir(exist_ok=True, parents=True)
    tech.mkdir(exist_ok=True, parents=True)
    taches = []
    dates = {r["id"]: r["date"] for r in lire("sources14.csv")}
    for k, h in refs.items():
        jour = dates[k] if k in dates else data[k]["dateparution"]
        url = (
            "https://www.boamp.fr/telechargements/FILES/PDF/"
            + jour[:7].replace("-", "/")
            + "/"
            + k
            + ".pdf"
        )
        taches.append((url, pdf / (k + ".pdf"), h))
    for r in lire("restaurations.csv"):
        taches.append((r["source"], tech / r["id"], r["sha256"]))
    if not reseau and any(not p.exists() for _, p, _ in taches):
        raise ValueError("Cache incomplet")
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(recuperer, taches))
    for f, x in zip(("lecture15", "suites15"), sorties(data), strict=True):
        comparer(f, x)
    for f, x in zip(("attributions15", "calendrier15"), publier(rep), strict=True):
        comparer(f, x)
    comparer("formulaires15", construire(rep))
    comparer("actes15", actes(pdf))
    comparer("pdf15", verifier_formulaires(pdf))
    comparer("technique15", technique(tech))
    controle(pdf)
    return len(ids), len(refs), len(taches) - len(refs)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    print(
        verifier_sources(
            root / "dila", root / "pdf", root / "tech", "--collecter" in sys.argv
        )
    )
