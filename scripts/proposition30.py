"""Sceller un correctif sur un poste jetable sans modifier la branche distante."""

import hashlib, subprocess, sys
from pathlib import Path
from scripts.publier_mise_a_jour_institutionnelle import verifier_portee


def git(*args):
    return subprocess.check_output(["git", *args])


def preparer(source, dossier):
    if git("diff", "--cached", "--name-only"):
        raise ValueError("index déjà modifié")
    noms = (
        git("ls-files", "--modified", "--others", "--exclude-standard", "-z")
        .decode()
        .split("\0")[:-1]
    )
    verifier_portee(source, noms)
    dossier.mkdir()
    lignes = []
    for nom in sorted(noms):
        p = Path(nom)
        if (
            p.is_symlink()
            or not p.is_file()
            or p.resolve() != Path.cwd() / p
            or "\n" in nom
        ):
            raise ValueError(nom)
        with p.open("rb") as f:
            lignes.append(
                hashlib.file_digest(f, "sha256").hexdigest() + "  " + nom + "\n"
            )
    (dossier / "empreintes").write_text("".join(lignes))
    (dossier / "base").write_bytes(git("rev-parse", "HEAD"))
    if noms:
        # Le référentiel produit aussi deux synthèses hors d’institutionnel.
        # Indexer uniquement les chemins validés, sans expansion de motifs.
        subprocess.run(
            [
                "git",
                "--literal-pathspecs",
                "add",
                "--pathspec-from-file=-",
                "--pathspec-file-nul",
            ],
            input=("\0".join(noms) + "\0").encode(),
            check=True,
        )
        ajoutes = git("diff", "--cached", "--name-only", "-z").decode().split("\0")[:-1]
        if sorted(ajoutes) != sorted(noms):
            raise ValueError("périmètre modifié")
    patch = dossier / "releve.patch"
    with patch.open("wb") as f:
        subprocess.run(["git", "diff", "--cached", "--binary"], stdout=f, check=True)
    if noms:
        git("apply", "--reverse", "--cached", "--check", str(patch))
        subprocess.run(
            ["sha256sum", "-c", str(dossier / "empreintes")],
            check=True,
            stdout=subprocess.DEVNULL,
        )
    with (dossier / "controle").open("wb") as f:
        subprocess.run(
            ["sha256sum", "base", "empreintes", "releve.patch"],
            cwd=dossier,
            stdout=f,
            check=True,
        )
    print(len(noms), "fichiers vérifiés")


if __name__ == "__main__":
    preparer(sys.argv[1], Path(sys.argv[2]))
