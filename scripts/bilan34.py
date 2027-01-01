"""Restaurer les paires de la campagne depuis les artefacts vérifiés de main."""

import hashlib, io, json, re, subprocess, sys, zipfile
from pathlib import Path
from datetime import datetime, timezone
from scripts.campagne34 import analyser
from scripts.distribution36 import distribution
from scripts.fenetres35 import analyser as fenetres


def gh(route):
    return subprocess.check_output(
        ["gh", "api", "repos/fraware/frontiere-interet-public/actions/" + route],
        timeout=90,
    )


def restaurer(d):
    page = 1
    while True:
        t = json.loads(gh(f"artifacts?per_page=100&page={page}"))["artifacts"]
        for a in t:
            if (
                not re.fullmatch(r"releve-ubuntu-24\.04-\d+-\d+", a["name"])
                or a["workflow_run"]["head_branch"] != "main"
                or not "2027-01-02" <= a["created_at"][:10] <= "2027-01-09"
            ):
                continue
            if a["expired"] or a["size_in_bytes"] > 5000000:
                raise ValueError(a["id"])
            b = gh(f"artifacts/{int(a['id'])}/zip")
            if "sha256:" + hashlib.sha256(b).hexdigest() != a["digest"]:
                raise ValueError(a["id"])
            p = d / str(a["id"])
            p.mkdir(exist_ok=True, parents=True)
            with zipfile.ZipFile(io.BytesIO(b)) as z:
                if "paire.json.gz" in z.namelist():
                    (p / "paire.json.gz").write_bytes(z.read("paire.json.gz"))
        if len(t) < 100:
            break
        page += 1


if __name__ == "__main__":
    d = Path(sys.argv[1])
    d.mkdir(parents=True, exist_ok=True)
    restaurer(d)
    fin = datetime.now(timezone.utc)
    x = analyser(d, fin)
    print(json.dumps(x["jours"]))
    (d / "bilan.json").write_text(json.dumps(x, indent=2))
    releves = fenetres(d, fin)
    (d / "fenetres35.json").write_text(json.dumps(releves, indent=2))
    (d / "distribution36.json").write_text(json.dumps(list(distribution(releves)), indent=2))
