"""Reconstituer les décaissements du lot 1 de Furiani. Centimes, avant annulation."""

from pathlib import Path
from datetime import datetime
import subprocess, re, sys, hashlib
from collections import Counter
from scripts.echantillons import ecrire

URL = "https://www.isula.corsica/assemblea/file/224267/"


def jour(s):
    return datetime.strptime(s, "%d/%m/%Y").date()


def produire(p):
    if not p.exists():
        subprocess.run(["curl", "-fsSL", URL, "-o", str(p)], check=True)
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    text = subprocess.check_output(
        ["pdftotext", "-layout", "-f", "163", "-l", "163", str(p), "-"]
    ).decode()
    if "14EIROO 001" not in text or "rejet n° 159" not in text:
        raise ValueError("Annexe inattendue")
    rows = []
    for line in text.splitlines():
        m = re.match(
            r"^(.+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+/\d+/\d+)\s+(\d+/\d+/\d+)\s+(.+)$",
            line,
        )
        if not m:
            continue
        nom, ea, mandat, bord, date_m, date_p, montants = m.groups()
        ht, tva, ttc, *_ = map(
            lambda s: int(s.replace(",", "").replace(" ", "")),
            re.findall(r"-?\d{1,3}(?: \d{3})*,\d\d", montants),
        )
        if ht + tva != ttc or jour(date_p) < jour(date_m):
            raise ValueError(line)
        rows.append(
            dict(
                marche="14EIROO 001",
                lot=1,
                annee=jour(date_p).year,
                beneficiaire=nom,
                etat_acompte=ea,
                mandat=mandat,
                bordereau=bord,
                mandatement=jour(date_m),
                paiement=jour(date_p),
                ht_centimes=ht,
                tva_centimes=tva,
                ttc_centimes=ttc,
                source=URL + "#page=163",
                sha256=h,
            )
        )
    return rows


if __name__ == "__main__":
    t = produire(Path(sys.argv[1]))
    c = Counter()
    s = Counter()
    for x in t:
        c[x["annee"]] += x["ttc_centimes"]
        s[x["beneficiaire"]] += x["ttc_centimes"]
    print(len(t), c, s, sum(c.values()))
    if sum(c.values()) != 683009080:
        raise ValueError(c)
    ecrire("paiements20.csv", t)
