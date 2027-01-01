"""Reprises sur copies neuves, avec ou sans composant, réseau local seul."""

import hashlib, json, os, shutil, socket, sys, tarfile, tempfile, time
from pathlib import Path
from scripts.autonomie27 import empreinte, mesurer, lire


def paquets(d):
    return {
        f.relative_to(d): f
        for f in (d / "dependances/_cacache/content-v2/sha512").glob("*/*/*")
        if f.is_file()
    }


def verifier(p, f):
    if "".join(p.parts[-3:]) != hashlib.sha512(f.read_bytes()).hexdigest():
        raise ValueError("intégrité du paquet")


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
    source = d / nom
    caches = {k: paquets(d / k) for k in lignes}
    autres = {p: f for k, c in caches.items() if k != nom for p, f in c.items()}
    commun = caches[nom].keys() & autres.keys()
    if not commun:
        raise ValueError("aucun composant commun")
    cible = max(commun, key=lambda p: (autres[p].stat().st_size, str(p)))
    for p, f in caches[nom].items():
        verifier(p, f)
    verifier(cible, autres[cible])
    os.environ["ARCHIVE_27"] = "rejouer"
    for mode in ("temoin", "retrait", "secours", "sans_pg"):
        with tempfile.TemporaryDirectory(dir=base) as tmp:
            r = Path(tmp) / nom
            shutil.copytree(source, r, symlinks=True)
            os.environ["PATH"] = (
                f"{r}/tool/node_modules/node-linux-x64/bin:{d}/cli/node_modules/.bin:/usr/bin:/bin"
            )
            if mode == "sans_pg":
                shutil.rmtree(r / "pg")
                if shutil.which("initdb"):
                    raise RuntimeError("base de secours implicite")
            if mode in ("retrait", "secours"):
                (r / cible).unlink()
            debut = time.monotonic()
            if mode == "secours":
                shutil.copyfile(autres[cible], r / cible)
                verifier(cible, r / cible)
            try:
                resultat = mesurer(r, lignes[nom], essais_http=45)
                etat = "succès" if resultat["code"] == 0 else "échec"
                log = r / (nom + ".controle")
                if (
                    etat == "échec"
                    and log.exists()
                    and "initdb: command not found" in log.read_text(errors="replace")
                ):
                    etat = "initdb absent"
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
                "COMPOSANT30 "
                + json.dumps(
                    dict(
                        application=nom,
                        mode=mode,
                        etat=etat,
                        secondes=round(time.monotonic() - debut, 3),
                        archive=sha,
                        composants=len(caches[nom]),
                        partages=len(commun),
                        objet="".join(cible.parts[-3:]),
                        octets=autres[cible].stat().st_size,
                        donneur=autres[cible].relative_to(d).parts[0],
                    )
                ),
                flush=True,
            )
            if mode in ("temoin", "secours") and etat != "succès":
                raise RuntimeError(mode)


if __name__ == "__main__":
    essai(Path(sys.argv[1]), os.environ["MODE30"])
