"""Conserver une réponse par unité légale des candidats au suivi 2027."""

from pathlib import Path
import subprocess, json, sys
from concurrent.futures import ThreadPoolExecutor


def collecter(p):
    def obtenir(k):
        f = p / k
        if not (k.isdigit() and len(k) == 9):
            raise ValueError(k)
        if not f.exists():
            a = subprocess.check_output(
                [
                    "curl",
                    "-fsSL",
                    "--max-time",
                    "45",
                    "--retry",
                    "2",
                    "https://recherche-entreprises.api.gouv.fr/search?q="
                    + k
                    + "&per_page=1",
                ]
            )
            if "results" not in json.loads(a):
                raise ValueError(k)
            f.write_bytes(a)

    with ThreadPoolExecutor(3) as pool:
        list(
            pool.map(
                obtenir, sorted({json.loads(l)[4][:9] for l in (p / "futur").open()})
            )
        )


if __name__ == "__main__":
    collecter(Path(sys.argv[1]))
