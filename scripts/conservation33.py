"""Restaurer le lot public ou contrôler le paquet hors dépôt en lecture seule."""

from pathlib import Path
import zipfile, lzma, sys, hashlib
from scripts.echantillons import DOSSIER, lire
from scripts.conservation32 import manifeste

D = DOSSIER / "observations33"


def controle(t):
    if len(t) != 16:
        raise ValueError("nombre de fichiers")
    for i, x in enumerate(t):
        k = ("amont", "national")[i % 2]
        if (
            x["flux"] != k
            or x["fichier"] != f"{i//2}-{k}.csv"
            or not 1 <= int(x["octets"]) <= 25000000
        ):
            raise ValueError(x)
    return t


def creer(d):
    t = controle(list(manifeste(d)))
    for k in ("amont", "national"):
        with lzma.open(
            D / (k + ".xz"),
            "xb",
            filters=[dict(id=lzma.FILTER_LZMA2, preset=1, dict_size=1 << 24)],
        ) as z:
            for x in t:
                if x["flux"] == k:
                    z.write((d / x["fichier"]).read_bytes())


def restaurer(d):
    d.mkdir(exist_ok=True, parents=True)
    t = controle(lire("originaux33.csv"))
    for k in ("amont", "national"):
        with lzma.open(D / (k + ".xz"), "rb") as z:
            for x in t:
                if x["flux"] != k:
                    continue
                b = z.read(int(x["octets"]))
                if (
                    len(b) != int(x["octets"])
                    or hashlib.sha256(b).hexdigest() != x["sha256"]
                ):
                    raise ValueError(x)
                with (d / x["fichier"]).open("xb") as f:
                    f.write(b)
            if z.read(1):
                raise ValueError("suffixe")
    with (d / "heures").open("x") as f:
        for x in t:
            print(x["fichier"], x["debut"], x["fin"], 0, file=f)
    if [{k: str(v) for k, v in x.items()} for x in manifeste(d)] != t:
        raise ValueError("journal")


def verifier(p):
    with zipfile.ZipFile(p) as z:
        t = lire("pieces33.csv")
        if len(t) + 1 != len(z.namelist()) or {x["nom"] for x in t} | {
            "pieces33.csv"
        } != set(z.namelist()):
            raise ValueError("liste")
        if z.read("pieces33.csv") != (DOSSIER / "pieces33.csv").read_bytes():
            raise ValueError("manifeste")
        for x in t:
            if z.getinfo(x["nom"]).file_size != int(x["octets"]):
                raise ValueError(x)
            with z.open(x["nom"]) as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != x["sha256"]:
                    raise ValueError(x)


if __name__ == "__main__":
    {"verifier": verifier, "creer": creer, "restaurer": restaurer}[sys.argv[1]](
        Path(sys.argv[2])
    )
