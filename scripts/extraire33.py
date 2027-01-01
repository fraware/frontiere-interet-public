"""Rejouer les sélections et vérifier les empreintes des éditions judiciaires."""

from pathlib import Path
import hashlib, sys, subprocess, tempfile, zipfile, re
from scripts.echantillons import lire


def candidat(t):
    return bool(
        re.search("marché|commande publique", t, re.I)
        and re.search("facture|décompte général", t, re.I)
        and re.search(
            r"(réglé|payé|versé|virement|mandaté|paiement (?:est )?intervenu|acquitté).{0,70}(?:20[12]\d|euros)",
            t,
            re.I,
        )
        and "société" in t
    )


def extraire(d):
    retenus = {x["membre"]: x for x in lire("justice33.csv")}
    d.mkdir(exist_ok=True, parents=True)
    for x in lire("editions33.csv"):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "mois.zip"
            subprocess.run(
                [
                    "curl",
                    "-fsSL",
                    "--max-time",
                    "180",
                    "--retry",
                    "2",
                    x["source"],
                    "-o",
                    str(p),
                ],
                check=True,
            )
            with p.open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != x["sha256"]:
                    raise ValueError(x["edition"])
            with zipfile.ZipFile(p) as z:
                if len(z.namelist()) != int(x["membres"]):
                    raise ValueError("membres")
                n = 0
                for m in z.namelist():
                    if not m.endswith(".xml"):
                        continue
                    b = z.read(m)
                    if not candidat(b.decode("utf-8-sig")):
                        continue
                    n += 1
                    if m in retenus:
                        if hashlib.sha256(b).hexdigest() != retenus.pop(m)["sha256"]:
                            raise ValueError(m)
                        with (d / m.replace("/", "_")).open("xb") as f:
                            f.write(b)
                if n != int(x["candidats"]):
                    raise ValueError("candidats")
    if retenus:
        raise ValueError("sélection absente")


if __name__ == "__main__":
    extraire(Path(sys.argv[1]))
