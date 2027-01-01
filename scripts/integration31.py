"""Rejouer les propositions dans un index indépendant avant archivage."""

import hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path
from scripts.publier_mise_a_jour_institutionnelle import verifier_portee


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def integrer(source, d):
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(tmp) / "index"))

        def git(*args):
            return subprocess.check_output(["git", *args], env=env)

        base = git("rev-parse", "HEAD").decode().strip()
        fichiers = ("base", "empreintes", "releve.patch")
        if any(
            (d / n).is_symlink() or not (d / n).is_file()
            for n in (*fichiers, "controle")
        ):
            raise ValueError("type")
        attendu = "".join(sha(d / n) + "  " + n + "\n" for n in fichiers)
        if (
            attendu != (d / "controle").read_text()
            or (d / "base").read_text() != base + "\n"
        ):
            raise ValueError("scellé ou base")
        git("read-tree", base)
        if (d / "releve.patch").stat().st_size:
            git("apply", "--cached", "--binary", str((d / "releve.patch").resolve()))
        chemins = (
            git("diff", "--cached", "--no-renames", "--name-only", "-z", base)
            .decode()
            .split("\0")[:-1]
        )
        verifier_portee(source, chemins)
        calcul = []
        for nom in sorted(chemins):
            if (
                git("--literal-pathspecs", "ls-files", "-s", "-z", "--", nom).split(
                    b" ", 1
                )[0]
                != b"100644"
            ):
                raise ValueError(nom)
            h = hashlib.sha256(git("show", ":" + nom)).hexdigest()
            calcul.append(h + "  " + nom + "\n")
        if "".join(calcul) != (d / "empreintes").read_text():
            raise ValueError("divergence")
        return dict(
            source=source,
            base=base,
            arbre=git("write-tree").decode().strip(),
            controle=sha(d / "controle"),
            fichiers=len(chemins),
        )


if __name__ == "__main__":
    d = Path(sys.argv[2])
    r = integrer(sys.argv[1], d)
    (d / "integration.json").write_text(json.dumps(r, sort_keys=True) + "\n")
    print(json.dumps(r))
