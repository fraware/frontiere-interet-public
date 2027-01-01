"""Conserver les réponses HTTP utiles octet pour octet, sans réécriture des CSV."""

import hashlib, lzma, sys, shutil, tempfile
from pathlib import Path
from datetime import datetime
from scripts.echantillons import DOSSIER, ecrire, lire
from scripts.irve23 import URL
from scripts.poste32 import URL as AMONT

D = DOSSIER / "observations32"
FLUX = {"amont": AMONT, "national": URL}


def manifeste(rep):
    precedent = None
    for i, ligne in enumerate((rep / "heures").read_text().splitlines()):
        f, debut, fin, code = ligne.split()
        cle = list(FLUX)[i % 2]
        if f != f"{i//2}-{cle}.csv" or code != "0":
            raise ValueError(f)
        a, b = map(datetime.fromisoformat, (debut, fin))
        if not a.tzinfo or not b.tzinfo or b < a or (precedent and a < precedent):
            raise ValueError(debut)
        precedent = b
        p = rep / f
        with p.open("rb") as h:
            yield dict(
                fichier=f,
                flux=cle,
                source=FLUX[cle],
                debut=debut,
                fin=fin,
                octets=p.stat().st_size,
                sha256=hashlib.file_digest(h, "sha256").hexdigest(),
            )


def creer(rep):
    t = list(manifeste(rep))
    if len(t) != 14:
        raise ValueError("sept couples requis")
    dest = DOSSIER / "originaux32.csv"
    if dest.exists() or any((D / (k + ".xz")).exists() for k in FLUX):
        raise FileExistsError("édition scellée")
    with tempfile.TemporaryDirectory(dir=D) as tmp:
        for k in FLUX:
            with lzma.open(Path(tmp) / (k + ".xz"), "wb", preset=7) as h:
                for x in t:
                    if x["flux"] == k:
                        with (rep / x["fichier"]).open("rb") as f:
                            shutil.copyfileobj(f, h)
        for k in FLUX:
            (Path(tmp) / (k + ".xz")).rename(D / (k + ".xz"))
    ecrire(dest.name, t)


def restaurer(rep):
    t = lire("originaux32.csv")
    rep.mkdir(parents=True, exist_ok=True)
    if len(t) != 14:
        raise ValueError("couverture")
    for k in FLUX:
        with lzma.open(D / (k + ".xz"), "rb") as h:
            for i, x in enumerate(t):
                if x["flux"] != k:
                    continue
                if (
                    x["fichier"] != f"{i//2}-{k}.csv"
                    or not 0 < int(x["octets"]) < 25000000
                ):
                    raise ValueError(x)
                b = h.read(int(x["octets"]))
                if (
                    len(b) != int(x["octets"])
                    or hashlib.sha256(b).hexdigest() != x["sha256"]
                ):
                    raise ValueError(x)
                with (rep / x["fichier"]).open("xb") as f:
                    f.write(b)
            if h.read(1):
                raise ValueError("suffixe inattendu")
    with (rep / "heures").open("x") as h:
        for x in t:
            print(x["fichier"], x["debut"], x["fin"], 0, file=h)
    if [{k: str(v) for k, v in x.items()} for x in manifeste(rep)] != t:
        raise ValueError("registre")


if __name__ == "__main__":
    {"creer": creer, "restaurer": restaurer}[sys.argv[1]](Path(sys.argv[2]))
