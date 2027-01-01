"""Chronométrer les reprises locales en répertoire neuf (Node et PostgreSQL préinstallés)."""

import hashlib, os, subprocess, sys, tarfile, tempfile, time
from pathlib import Path
from scripts.echantillons import lire, ecrire


def mesurer(cache, r, *, essais_http=5, avant_installation=None, apres_installation=None):
    if type(essais_http) is not int or not 0 <= essais_http <= 60:
        raise ValueError("Nombre de relances HTTP hors limites")
    nom = r["id"]
    archive = cache / (nom + ".tgz")
    if hashlib.sha256(archive.read_bytes()).hexdigest() != r["sha256"]:
        raise ValueError(nom)
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        root = Path(tmp)
        env = dict(
            PATH=os.environ["PATH"],
            HOME=tmp,
            CI="true",
            NG_CLI_ANALYTICS="false",
            NG_BUILD_MAX_WORKERS="2",
        )
        for k in ("pg", "tool"):
            (root / k).symlink_to(cache / k, target_is_directory=True)
        if nom.startswith("agrements"):
            env["PATH"] = (
                str(root / "tool/node_modules/node-linux-x64/bin") + ":" + env["PATH"]
            )
        start = time.monotonic()
        with tarfile.open(archive) as tf:
            tf.extractall(
                root, members=(x for x in tf if x.isfile() or x.isdir()), filter="data"
            )
            (root / tf.getnames()[0].split("/")[0]).rename(root / nom)

        if avant_installation is not None:
            avant_installation(root / nom)

        def lancer(cmd, phase, local=False, install=False):
            e = env.copy()
            if install:
                for k in (
                    "https_proxy",
                    "http_proxy",
                    "npm_config_https_proxy",
                    "NODE_EXTRA_CA_CERTS",
                ):
                    if k in os.environ:
                        e[k] = os.environ[k]
                e["npm_config_cache"] = str(root / "npm-vierge")
            log = cache / (nom + "." + phase)
            with log.open("wb") as f:
                return subprocess.call(
                    cmd,
                    cwd=root / nom if local else root,
                    env=e,
                    stdout=f,
                    stderr=subprocess.STDOUT,
                )

        # En phase isolée, ne jamais consulter le cache du compte de travail.
        phase27 = os.environ.get("ARCHIVE_27")
        if phase27 == "rejouer":
            (cache / "dependances").rename(root / "npm-vierge")
            env["npm_config_offline"] = "true"
        controle = os.environ.get("REPRISE_26") == "1"
        if controle:
            from scripts.dependances26 import verifier

            froid, chaud = verifier(lancer, root, nom, cache)
            vide = froid()
        pret = time.monotonic()
        installation = lancer(
            [
                "npm",
                "ci",
                "--ignore-scripts",
                "--no-fund",
                "--fetch-retries=1",
                "--fetch-timeout=90000",
                "--no-audit",
                "--maxsockets=35",
            ],
            "installation",
            True,
            True,
        )
        inst = time.monotonic()
        if installation:
            raise RuntimeError(nom)
        if apres_installation is not None:
            apres_installation(root / nom)
        if phase27 == "preparer":
            (root / "npm-vierge").rename(cache / "dependances")
        if controle:
            chaud(vide)
        compile_fin = inst
        if nom == "estime":
            code = lancer(
                ["node_modules/.bin/ng", "build", "--configuration", "production"],
                "construction",
                True,
            )
            compile_fin = time.monotonic()
            if not code:
                code = lancer(
                    ["node", str(Path("scripts/estime19.cjs").resolve())],
                    "controle",
                    True,
                )
        else:
            code = lancer(
                [
                    "bash",
                    str(Path("scripts/reprise21.sh").resolve()),
                    "54551" if nom.startswith("agrements") else "54552",
                    str(essais_http),
                ],
                "controle",
            )
        fin = time.monotonic()
        if nom == "suite.territoriale" and code == 0:
            compile_fin = float((root / "fin_build").read_text())
        return dict(
            id=nom,
            archive=r["sha256"],
            preparation_s=round(pret - start, 2),
            installation_s=round(inst - pret, 2),
            construction_et_base_s=(
                round(compile_fin - inst, 2)
                if nom != "agrements-assistants-maternels-et-familiaux"
                else ""
            ),
            controle_s=round(fin - compile_fin, 2),
            total_s=round(fin - start, 2),
            code=code,
        )


if __name__ == "__main__":
    t = []
    for r in lire("reprise19.csv"):
        row = mesurer(Path(sys.argv[1]).resolve(), r)
        print(row, flush=True)
        t.append(row)
    ecrire("mesures21.csv", t)
