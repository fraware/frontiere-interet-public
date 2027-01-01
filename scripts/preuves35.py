"""Conserver les pièces contrôlées sans réinclure les six éditions nationales."""

from pathlib import Path
import hashlib, sys, zipfile
from scripts.echantillons import DOSSIER, ecrire, lire


def verifier(p):
    rows = lire("pieces35.csv")
    with zipfile.ZipFile(p) as z:
        if (
            sorted(z.namelist())
            != sorted([r["piece"] for r in rows] + ["pieces35.csv"])
            or z.testzip() is not None
        ):
            raise ValueError("contenu")
        if z.read("pieces35.csv") != (DOSSIER / "pieces35.csv").read_bytes():
            raise ValueError("index")
        for r in rows:
            b = z.read(r["piece"])
            if (
                len(b) != int(r["octets"])
                or hashlib.sha256(b).hexdigest() != r["sha256"]
            ):
                raise ValueError(r["piece"])
    print(len(rows), hashlib.sha256(p.read_bytes()).hexdigest())


def creer(d, p):
    rows = []
    with zipfile.ZipFile(p, "x", compression=zipfile.ZIP_DEFLATED) as z:
        for f in sorted(d.rglob("*")):
            if not f.is_file():
                continue
            k = f.relative_to(d).as_posix()
            b = f.read_bytes()
            rows.append(
                dict(piece=k, octets=len(b), sha256=hashlib.sha256(b).hexdigest())
            )
            z.writestr(k, b)
        ecrire("pieces35.csv", rows)
        z.write(DOSSIER / "pieces35.csv", "pieces35.csv")
    verifier(p)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        creer(Path(sys.argv[1]), Path(sys.argv[2]))
    else:
        verifier(Path(sys.argv[1]))
