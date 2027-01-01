"""Contrôler le contenu avant de proposer un correctif Git, sans accès en écriture."""

import csv, hashlib, json, sys, subprocess
from pathlib import Path
from scripts.publier_mise_a_jour_institutionnelle import verifier_portee


def controler(base, source, paths):
    verifier_portee(source, paths)
    for nom in paths:
        p = base / nom
        if (
            not p.is_file()
            or p.is_symlink()
            or p.resolve() != base.resolve() / nom
            or not 0 < p.stat().st_size <= 20000000
        ):
            raise ValueError(nom)
        if p.suffix == ".json":
            nouveau = json.loads(p.read_bytes())
            if not nouveau:
                raise ValueError(nom)
            ancien = subprocess.run(
                ["git", "show", "HEAD:" + nom], cwd=base, capture_output=True
            )
            if ancien.returncode == 0:
                precedent = json.loads(ancien.stdout)
                if type(precedent) != type(nouveau):
                    raise ValueError(nom)
                if isinstance(nouveau, dict):
                    for cle in ("controle_le", "observe_le"):
                        if cle in precedent and nouveau.get(cle, "") < precedent[cle]:
                            raise ValueError(nom)
        elif p.suffix == ".jsonl":
            with p.open() as f:
                if any(not isinstance(json.loads(line), dict) for line in f):
                    raise ValueError(nom)
        elif p.suffix == ".csv":
            with p.open(encoding="utf-8-sig", newline="") as f:
                rows = csv.reader(f, delimiter=";" if ";" in f.readline() else ",")
                f.seek(0)
                n = len(next(rows))
                if n < 2 or any(len(row) != n for row in rows):
                    raise ValueError(nom)
        else:
            raise ValueError(nom)
        print(hashlib.sha256(p.read_bytes()).hexdigest(), nom)


if __name__ == "__main__":
    files = (
        subprocess.check_output(
            ["git", "ls-files", "--modified", "--others", "--exclude-standard", "-z"]
        )
        .decode()
        .split("\0")[:-1]
    )
    controler(Path.cwd(), sys.argv[1], files)
