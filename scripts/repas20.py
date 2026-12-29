"""Contrôle du tableau 1 de l'annexe 6. Les euros sont convertis en centimes."""

from scripts.echantillons import ecrire
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
import hashlib, sys, subprocess, re

URL = "https://www.ccomptes.fr/sites/default/files/2026-06/BFR2026-18.pdf"


def produire(p):
    if not p.exists():
        subprocess.run(["curl", "-fsSL", URL, "-o", str(p)], check=True)
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if h != "e00534b820ff39bdc75d9c6b59ab59feb53d7982e1db06b0b2d0aaa63ed963bc":
        raise ValueError(h)
    pages = (
        subprocess.check_output(["pdftotext", "-layout", str(p), "-"])
        .decode()
        .split("\f")
    )
    idx, texte = next(
        (i, t)
        for i, t in enumerate(pages, 1)
        if "Tarifs, coût réel de revient" in t and "137 842" in t
    )
    rows = []
    lines = texte.splitlines()
    for j, line in enumerate(lines):
        if not re.match("^(Collège|Lycée)", line.strip()):
            continue
        nom = line.strip() + " " + lines[j + 2].strip()
        val = lines[j + 1].replace("3,23107", "3,23")
        m = re.search(
            r"(\d,\d\d)\s+(\d{2,3} \d{3}\s*,\s*\d\d)\s+(\d{2,3} \d{3})\s*$", val
        )
        if not m:
            raise ValueError(val)
        publie, achats, n = [int(re.sub(r"\D", "", x)) for x in m.groups()]
        cout = val.split()[0] if "Aragon" not in nom else ""
        unite = int((D(achats) / n).quantize(D("1"), rounding=ROUND_HALF_UP))
        total = int(D(cout.replace(",", ".")) * 100) * n if cout else None
        rows.append(
            dict(
                etablissement=nom,
                annee=2024,
                achats_ttc_centimes=achats,
                repas=n,
                denrees_publie_centimes=publie,
                denrees_calcule_centimes=unite,
                ecart_centimes=unite - publie,
                cout_estime_eur=cout,
                total_implicite_centimes=total,
                hors_denrees_implicite_centimes=total - achats if total else None,
                source=f"{URL}#page={idx}",
                sha256=h,
            )
        )
    if len(rows) != 11:
        raise ValueError(len(rows))
    return rows


if __name__ == "__main__":
    ecrire("repas20.csv", produire(Path(sys.argv[1])))
