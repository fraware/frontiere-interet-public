"""Contrôles négatifs dans le répertoire jetable d'une reconstruction."""

import subprocess, time, json


def verifier(lancer, root, nom, cache):
    npm = ["npm", "ci", "--offline", "--no-audit", "--no-fund", "--ignore-scripts"]

    def essai(cmd, phase, install):
        debut = time.monotonic()
        code = lancer(cmd, phase, True, install)
        texte = (cache / (nom + "." + phase)).read_text(errors="replace")
        signal = next(
            (x for x in ("ENOTCACHED", "ECONNREFUSED", "ETIMEDOUT") if x in texte), ""
        )
        return [code, signal, round(time.monotonic() - debut, 3)]

    def froid():
        return essai(npm, "vide", True)

    def chaud(vide):
        chaud = essai(npm, "rempli", True)
        pg = None
        if nom != "estime" and not chaud[0]:
            commande = (
                ["npm", "run", "database:migrate"]
                if nom.startswith("agrements")
                else ["node_modules/.bin/drizzle-kit", "push", "--force"]
            )
            pg = essai(
                [
                    "timeout",
                    "45",
                    "env",
                    "DATABASE_URL=postgresql://bench@127.0.0.1:54559/postgres",
                    "npm_config_offline=true",
                    *commande,
                ],
                "sans_base",
                False,
            )
        print(
            "DEPENDANCE26 "
            + json.dumps(dict(application=nom, vide=vide, rempli=chaud, sans_base=pg)),
            flush=True,
        )
        if chaud[0] or not vide[0] or vide[1] != "ENOTCACHED":
            raise RuntimeError("installation hors ligne")

    return froid, chaud
