"""Préparer les lots privés et contrôler les retours après gel par le dépositaire."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile

from scripts.contre_enquete import RACINE, formulaire, rapprocher

BASE = RACINE / "evaluation/contre_enquete"


def empreinte(data):
    return sha256(data).hexdigest()


def preparer(dest):
    if dest.resolve().is_relative_to(RACINE):
        raise ValueError("Choisir un nouveau répertoire privé hors du dépôt")
    texte = (BASE / "README.md").read_text(encoding="utf-8")
    consigne = texte.split("## Consigne à transmettre seule avec le lot\n", 1)[1].split("\n## ")[0]
    dest.mkdir(mode=0o700, exist_ok=False)
    for lecteur in "AB":
        with ZipFile(dest / f"{lecteur}.zip", "x") as z:
            z.writestr("consigne.txt", consigne.strip() + "\n")
            z.writestr("releve.csv", formulaire(lecteur))
    manifeste = {p.name: empreinte(p.read_bytes()) for p in dest.glob("*.zip")}
    (dest / "empreintes.json").write_text(json.dumps(manifeste, indent=2), encoding="utf-8")
    return manifeste


def bilan(a, b, gel_a, gel_b):
    """Les empreintes doivent provenir du dépôt préalable auprès du tiers."""
    with tempfile.TemporaryDirectory() as temporaire:
        copies = []
        for lettre, src, gel in (("A", a, gel_a), ("B", b, gel_b)):
            data = src.read_bytes()
            if empreinte(data) != gel:
                raise ValueError(f"Retour {lettre} différent du fichier gelé")
            copie = Path(temporaire) / lettre
            copie.write_bytes(data)
            copies.append(copie)
        lignes = rapprocher(*copies)
    n = len(lignes)
    a_lu = sum(r["A"][0][0] == "lu" for r in lignes.values())
    b_lu = sum(r["B"][0][0] == "lu" for r in lignes.values())
    deux = sum(r["deux_lectures"] for r in lignes.values())
    return dict(pieces=n, A=a_lu, B=b_lu, ensemble=deux,
                aucune=n - a_lu - b_lu + deux, une_seule=a_lu + b_lu - 2*deux,
                statut="adjudication_humaine_requise")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    groupe = p.add_mutually_exclusive_group(required=True)
    groupe.add_argument("--preparer", type=Path)
    groupe.add_argument("--bilan", nargs=4, metavar=("A", "B", "SHA_A", "SHA_B"))
    args = p.parse_args()
    try:
        if args.preparer:
            resultat = preparer(args.preparer)
        else:
            a, b, x, y = args.bilan
            resultat = bilan(Path(a), Path(b), x, y)
        print(json.dumps(resultat, indent=2))
    except (ValueError, OSError) as exc:
        p.error(str(exc))
