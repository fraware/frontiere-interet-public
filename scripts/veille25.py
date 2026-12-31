"""Conserver une lecture datée et chaque échec, sans soumettre de formulaire."""

import json, sys
from pathlib import Path
from scripts.parcours24 import produire, CIBLES


def observer(d):
    t = list(produire())
    if {r["service"] for r in t} != set(CIBLES) or len(t) != len(CIBLES):
        raise ValueError("périmètre")
    d.mkdir(exist_ok=True, parents=True)
    with (d / (t[0]["instant"][:19].replace(":", "-") + ".json")).open("x") as f:
        json.dump(t, f, ensure_ascii=False, indent=2)
        f.write("\n")


if __name__ == "__main__":
    observer(Path(sys.argv[1]))
