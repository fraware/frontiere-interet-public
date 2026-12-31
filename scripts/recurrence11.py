"""Présence de références de procédures sur les trois exercices."""

from scripts.echantillons import lire, ecrire
from scripts.suivi_sepia import normaliser
from pathlib import Path
import re, sys, subprocess
from hashlib import sha256


def auditer(base):
    c = {
        (r["acheteur"], r["secteur"])
        for r in lire("recurrence.csv")
        if len(r["exercices"].split()) == 3
    }
    lignes = []
    for y in range(2023, 2026):
        for r in lire(f"signaux{y}.csv"):
            a = normaliser(r["acheteur"])
            if (a, r["secteur"]) not in c:
                continue
            k = r["id"]
            pdf = base / (k + ".pdf")
            u = (
                "https://www.boamp.fr/telechargements/FILES/PDF/"
                + r["date"][:7].replace("-", "/")
                + "/"
                + k
                + ".pdf"
            )
            h = uuid = ""
            if pdf.exists() and pdf.read_bytes().startswith(b"%PDF-"):
                h = sha256(pdf.read_bytes()).hexdigest()
                t = subprocess.check_output(
                    ["pdftotext", "-layout", str(pdf), "-"]
                ).decode()
                m = re.search(
                    r"identifiant de la proc.dure\s*:\s*([0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12})",
                    t,
                    re.I,
                )
                if m:
                    uuid = m[1].lower()
            lignes.append(
                dict(
                    acheteur=a,
                    secteur=r["secteur"],
                    exercice=y,
                    id=k,
                    procedure=uuid,
                    pdf=u,
                    sha256=h,
                    objet=r["objet"],
                )
            )
    return sorted(lignes, key=lambda r: r["acheteur"])


if __name__ == "__main__":
    ecrire("repetition.csv", auditer(Path(sys.argv[1])))
