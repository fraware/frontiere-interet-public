"""Tester une suppression par tercile de taille et par disponibilité d'une copie externe."""

import hashlib, json, os, shutil, socket, sys, tarfile, tempfile, time
from pathlib import Path
from scripts.composants30 import paquets, verifier
from scripts.autonomie27 import empreinte, mesurer, lire


def stratifier(nom, cache, autres):
    """Sélection déterministe parmi les objets réellement conservés, sans résultat en entrée."""
    for partage in (True, False):
        t = sorted(
            (cache[p].stat().st_size, p) for p in cache if (p in autres) == partage
        )
        if len(t) < 3:
            raise ValueError("strate insuffisante")
        for i in range(3):
            s = t[len(t) * i // 3 : len(t) * (i + 1) // 3]

            def ordre(item):
                return hashlib.sha256(f"31/{nom}/{item[1]}".encode()).digest()

            taille, p = min(s, key=ordre)
            yield p, dict(
                partage=partage,
                tercile=i + 1,
                effectif=len(s),
                minimum=s[0][0],
                maximum=s[-1][0],
                octets=taille,
                objet="".join(p.parts[-3:]),
            )


def essai(base, nom):
    if {n for _, n in socket.if_nameindex()} != {"lo"}:
        raise RuntimeError("interfaces")
    archive = base / "ressources.tar"
    sha = empreinte(archive)
    if sha != (base / "empreinte").read_text():
        raise ValueError("archive")
    lignes = {a["id"]: a for a in lire("reprise19.csv")}
    d = base / "original"
    d.mkdir()
    with tarfile.open(archive) as tf:
        tf.extractall(d, filter="data")
    cache = paquets(d / nom)
    autres = {p: f for k in lignes if k != nom for p, f in paquets(d / k).items()}
    for p, f in cache.items():
        verifier(p, f)
    os.environ["ARCHIVE_27"] = "rejouer"

    def executer(mode, p=None, meta=None):
        with tempfile.TemporaryDirectory(dir=base) as tmp:
            r = Path(tmp) / nom
            shutil.copytree(d / nom, r, symlinks=True)
            os.environ["PATH"] = (
                f"{r}/tool/node_modules/node-linux-x64/bin:{d}/cli/node_modules/.bin:/usr/bin:/bin"
            )
            if p is not None:
                (r / p).unlink()
            debut = time.monotonic()
            donneur = ""
            if mode == "secours":
                f = autres.get(p, cache[p])
                donneur = f.relative_to(d).parts[0]
                verifier(p, f)
                shutil.copyfile(f, r / p)
                verifier(p, r / p)
            try:
                resultat = mesurer(r, lignes[nom], essais_http=45)
                etat = "succès" if resultat["code"] == 0 else "échec"
            except RuntimeError:
                log = r / (nom + ".installation")
                if (
                    mode != "retrait"
                    or not log.exists()
                    or "ENOTCACHED" not in log.read_text(errors="replace")
                ):
                    raise
                etat = "ENOTCACHED"
            print(
                "OBS31 "
                + json.dumps(
                    dict(
                        application=nom,
                        archive=sha,
                        mode=mode,
                        donneur=donneur,
                        etat=etat,
                        secondes=round(time.monotonic() - debut, 3),
                        **(meta or {}),
                    )
                ),
                flush=True,
            )
            if mode != "retrait" and etat != "succès":
                raise RuntimeError(mode)

    cibles = list(stratifier(nom, cache, autres))
    executer("temoin")
    for p, meta in cibles:
        executer("retrait", p, meta)
        executer("secours", p, meta)


if __name__ == "__main__":
    essai(Path(sys.argv[1]), os.environ["MODE31"])
