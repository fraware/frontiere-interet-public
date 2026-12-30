"""Rapports du jury TSIC classe normale. Ne pas confondre admission et prise de poste."""

from scripts.echantillons import ecrire
from pathlib import Path
import hashlib, sys, subprocess

SOURCES = {
    2023: (
        "https://www.interieur.gouv.fr/sites/minint/files/medias/documents/2024-01/Rapport%20du%20jury%20-%20TSIC%20CN_0.pdf",
        "5e2f59373fc36dfd5fd0a930a9693d19e263a0f777b233e0e1765d377ddf4bb3",
    ),
    2025: (
        "https://www.interieur.gouv.fr/sites/minint/files/medias/documents/2025-11/Rapport%20du%20jury%20TSIC%20CN%202025_0.pdf",
        "39bbce09a711a48825af5365ea983c2957bc37362bf628924acfccb951ef4b26",
    ),
    2026: (
        "https://www.interieur.gouv.fr/sites/minint/files/medias/documents/2026-07/rapport%20de%20jury%20TSIC%20CN%2026_0.pdf",
        "4f793e3daea660730b4afe5934e4b6ea9bcf7a6624d7232197619f992fc78f1b",
    ),
}
# Transcription des tableaux statistiques, pages 2 et 3 en 2023, première page ensuite.
TABLE = {
    (2023, "interne"): [
        ("National", 60, 78, 59, 40, 24, 0),
        ("Sud", 13, 12, 10, 6, 3, 0),
        ("Sud-Est", 8, 9, 6, 4, 2, 0),
    ],
    (2023, "externe"): [
        ("National", 90, 310, 190, 140, 80, 0),
        ("Sud", 20, 54, 25, 19, 5, 0),
        ("Sud-Est", 12, 37, 15, 14, 10, 0),
    ],
    (2025, "interne"): [
        ("National", 27, 57, 40, 22, 13, 0),
        ("Est", 1, 12, 4, 2, 0, 0),
    ],
    (2025, "externe"): [
        ("National", 41, 425, 247, 127, 41, 23),
        ("Est", 2, 147, 60, 13, 2, 5),
    ],
    (2026, "interne"): [
        ("National", 41, 67, 43, 13, 5, 0),
        ("Est", 5, 16, 10, 7, 3, 0),
    ],
    (2026, "externe"): [
        ("National", 61, 487, 270, 164, 61, 28),
        ("Est", 7, 70, 26, 17, 7, 4),
    ],
}


def produire(p):
    p.mkdir(parents=True, exist_ok=True)
    for an, (url, h) in SOURCES.items():
        f = p / f"tsic{an}.pdf"
        if not f.exists():
            subprocess.run(
                ["curl", "-fsSL", "--max-time", "60", url, "-o", str(f)], check=True
            )
        if hashlib.sha256(f.read_bytes()).hexdigest() != h:
            raise ValueError(f)
    for (an, voie), lignes in TABLE.items():
        page = (2 if voie == "interne" else 3) if an == 2023 else 1
        for zone, n, i, presents, a, lp, lc in lignes:
            if not (i >= presents >= a >= lp + lc >= 0 and n >= lp):
                raise ValueError(zone)
            yield dict(
                session=an,
                voie=voie,
                zone=zone,
                postes=n,
                inscrits=i,
                presents=presents,
                admissibles=a,
                liste_principale=lp,
                liste_complementaire=lc,
                deficit_liste=n - lp,
                part_non_couverte=round((n - lp) / n, 6),
                prises_de_poste="",
                source=SOURCES[an][0] + f"#page={page}",
                sha256=SOURCES[an][1],
            )


if __name__ == "__main__":
    ecrire("concours23.csv", list(produire(Path(sys.argv[1]))))
