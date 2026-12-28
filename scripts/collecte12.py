"""Relecture par identifiants dans le catalogue complet de la DILA."""

from scripts.echantillons import lire
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys, json, subprocess, re
from urllib.parse import urlencode

URL = "https://boamp-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/boamp/records"


def appel(params):
    data = subprocess.check_output(
        [
            "curl",
            "-fsSL",
            "--max-time",
            "55",
            "--retry",
            "1",
            URL + "?" + urlencode(params),
        ]
    )
    return json.loads(data)


def enregistrer(rep, ids):
    if not all(re.fullmatch(r"\d{2}-\d+", k) for k in ids):
        raise ValueError(ids)
    try:
        result = appel(
            dict(
                where="idweb in (" + ",".join("'" + k + "'" for k in ids) + ")",
                limit=len(ids),
            )
        )
        for v in result["results"]:
            k = v["idweb"]
            if k not in ids or not v["donnees"]:
                raise ValueError(k)
            (rep / (k + ".json")).write_text(
                json.dumps(v, ensure_ascii=False, sort_keys=True)
            )
    except (ValueError, subprocess.CalledProcessError) as exc:
        print(str(exc)[:65], flush=True)
    rest = [k for k in ids if not (rep / (k + ".json")).exists()]
    if rest and len(ids) > 1:
        for k in rest:
            enregistrer(rep, [k])


def collecter(rep, ids):
    rep.mkdir(exist_ok=True, parents=True)
    rest = [k for k in ids if not (rep / (k + ".json")).exists()]
    with ThreadPoolExecutor(4) as pool:
        list(
            pool.map(
                lambda chunk: enregistrer(rep, chunk),
                [rest[i : i + 15] for i in range(0, len(rest), 15)],
            )
        )
    if any(not (rep / (k + ".json")).exists() for k in ids):
        raise ValueError("Collecte incomplète")


if __name__ == "__main__":
    collecter(
        Path(sys.argv[1]),
        [r["id"] for y in range(2023, 2026) for r in lire(f"signaux{y}.csv")],
    )
