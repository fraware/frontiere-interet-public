"""Contrôler les sources BOAMP et les relations arithmétiques sans inférer un paiement."""

from pathlib import Path
from decimal import Decimal as D
from hashlib import sha256
import re, sys, subprocess
from scripts.echantillons import lire

# Fragments numériques propres aux lots, contrôlés sur le texte des PDF.
REPÈRES = {
    "25-128884": ["204,243.31", "annuel et en € TTC"],
    "25-137697": ["63,518"],
    "25-140304": ["66,602.95"],
    "25-53218": ["35000 euros"],
    "25-110888": ["38 400,00"],
    "25-67978": ["120 lits", "7 300 m²", "17 200 000,00"],
    "25-24729": ["2000000 euros", "45233142", "(en mois) : 48"],
    "25-33083": ["4000000 euros", "(en mois) : 24"],
    "25-84350": ["10 000 / montant maximal 50 000"],
    "25-104136": ["60,000 Euro"],
    "25-98409": ["45545 euros"],
    "24-99558": ["6,193,332"],
    "25-44262": ["500000.0 euros"],
    "25-42508": ["15,000 Euro", "LOT-0009"],
    "24-125337": ["15.000 euros", "65.000 euros"],
    "25-49221": ["15.000 euros", "65.000 euros", "LOT-0006", "15,000 Euro"],
    "25-73387": ["5,600,000 Euro"],
    "25-85005": ["1 600 000 euros", "1 400 000 euros"],
    "25-86436": ["400,000 Euro"],
    "25-34451": ["80 000 euros"],
    "25-84128": ["80 000 euros", "320,000 Euro"],
    "25-26992": [
        "227,629 Euro",
        "27/01/2025",
        "311 248 637 00440",
        "311 248 637 00804",
    ],
    "25-46543": ["CCAS"],
    "25-118864": ["85,277.6"],
    "25-141747": ["27,737.46", "52-2/2025"],
}


def controle(rep=None):
    marches = lire("strictes.csv")
    dossiers = lire("perimetres14.csv")
    sources = lire("sources14.csv")
    if len(marches) != 40 or [r["paire"] for r in dossiers] != list(
        map(str, range(1, 21))
    ):
        raise ValueError("Couverture")
    attendus = {}
    for i, r in enumerate(marches):
        cote = "ab"[i % 2]
        f = dossiers[i // 2]
        if f["paire"] != r["paire"] or not all(
            f[c]
            for c in (
                "constat_" + cote,
                "quantite_" + cote,
                "piece_necessaire",
                "decision",
            )
        ):
            raise ValueError(i)
        for k in f["avis_" + cote].split():
            attendus[k] = (r["paire"], cote, r["siret"])
    if set(attendus) != set(REPÈRES):
        raise ValueError("Liste des pièces")
    for a in sources:
        k = a["id"]
        if attendus.pop(k) != (
            a["paire"],
            a["cote"],
            a["siret_decp"],
        ) or not re.fullmatch("[a-f0-9]{64}", a["sha256"]):
            raise ValueError(k)
        if rep is None:
            continue
        p = rep / (k + ".pdf")
        if sha256(p.read_bytes()).hexdigest() != a["sha256"]:
            raise ValueError(p)
        t = " ".join(
            subprocess.check_output(["pdftotext", "-layout", str(p), "-"])
            .decode()
            .split()
        )
        if (a["siret_decp"] in t.replace(" ", "")) != (k != "24-99558"):
            raise ValueError(k)
        for motif in REPÈRES[k]:
            if motif.casefold() not in t.casefold():
                raise ValueError((k, motif))
    if attendus:
        raise ValueError(attendus)
    for rang, v in {
        2: D("204243.31") * 5,
        7: 38400,
        11: 50000 * 4,
        15: 45545,
        27: 5600000 // 4,
        28: 1400000,
        31: 80000 * 4,
        33: D(227629) - D("47345.32"),
        38: D("27737.46") * 4,
    }.items():
        if D(marches[rang - 1]["montant"]) != v:
            raise ValueError(rang)
    return len(sources)


if __name__ == "__main__":
    print(controle(Path(sys.argv[1])))
