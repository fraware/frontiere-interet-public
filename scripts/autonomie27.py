"""Empaqueter les ressources de trois reprises puis rejouer sans accès réseau."""

from pathlib import Path
import os, json, sys, hashlib, subprocess, tarfile, socket
from scripts.echantillons import lire
from scripts.chronometre21 import mesurer


def empreinte(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def preparer(p):
    # L'archive reste locale à la machine jetable. Aucun secret ni journal.
    with tarfile.open(p / "ressources.tar", "x") as out:
        out.add(p / "cli", "cli")
        for x in lire("reprise19.csv"):
            k = x["id"]
            for fichier in ["pg", "tool", k + ".tgz", "dependances/_cacache"]:
                out.add(p / "initial" / k / fichier, k + "/" + fichier)
    (p / "empreinte").write_text(empreinte(p / "ressources.tar"))


def rejouer(p):
    # sysfs peut refléter le montage de l’hôte. Vérifier les interfaces du processus.
    interfaces = {nom for _, nom in socket.if_nameindex()}
    print("Interfaces", sorted(interfaces), flush=True)
    if interfaces != {"lo"}:
        raise RuntimeError("réseau non isolé")
    a = p / "ressources.tar"
    h = empreinte(a)
    if h != (p / "empreinte").read_text():
        raise ValueError("archive altérée")
    d = p / "vierge"
    d.mkdir()
    with tarfile.open(a) as tf:
        tf.extractall(d, filter="data")
    os.environ["ARCHIVE_27"] = "rejouer"
    mauvais = []
    for x in lire("reprise19.csv"):
        k = x["id"]
        os.environ["PATH"] = (
            f"{d/k}/tool/node_modules/node-linux-x64/bin:{d}/cli/node_modules/.bin:/usr/bin:/bin"
        )
        try:
            r = mesurer(d / k, x, essais_http=45)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as e:
            r = dict(id=k, code=-1, erreur=str(e)[:160])
        print(
            "AUTONOMIE27 "
            + json.dumps(dict(**r, ressources=h, octets=a.stat().st_size)),
            flush=True,
        )
        if r["code"] != 0:
            mauvais.append(k)
    if mauvais:
        raise RuntimeError(mauvais)


if __name__ == "__main__":
    {"preparer": preparer, "rejouer": rejouer}[sys.argv[1]](Path(sys.argv[2]).resolve())
