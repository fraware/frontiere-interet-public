"""Présenter les créneaux manquants de la campagne sans interpolation."""

from datetime import datetime, timezone, timedelta
from pathlib import Path
import sys, json, csv
from scripts.irve23 import parc, URL
from scripts.continuite23 import analyser

DEBUT = datetime(2026, 12, 30, 18, tzinfo=timezone.utc)


def lire_heures(p, fin):
    for i in range(720):
        h = DEBUT + timedelta(hours=i)
        if h >= fin:
            break
        f = p / h.strftime("%Y-%m-%d/%H.jsonl")
        if not f.exists():
            if h + timedelta(hours=1) <= fin:
                yield dict(fin=h.isoformat(), source=URL, erreur="créneau absent")
            continue
        x = json.loads(f.read_text(encoding="utf8"))
        d = datetime.fromisoformat(x["fin"])
        if not h <= d < h + timedelta(hours=1) or d > fin:
            raise ValueError(f)
        yield x


def indicateurs(ids, rows):
    """Recouper les états du même flux sans leur attribuer une cause technique."""
    par_reseau = {}
    for i, k in enumerate(ids):
        par_reseau.setdefault(k[:5], []).append(i)

    def verifier():
        nonlocal courant
        for courant in rows:
            if "erreur" not in courant:
                for cle, codes in (("prises", "FHM?-"), ("moins_une_heure", "01?-")):
                    v = courant[cle]
                    if len(v) != len(ids) or set(v) - set(codes):
                        raise ValueError(cle)
            yield courant

    courant = None
    for ligne in analyser(ids, verifier(), 5400):
        indices = par_reseau.get(ligne["reseau"])
        recent = confirme = contraste = ""
        if indices:
            recent = sum(courant["moins_une_heure"][i] == "1" for i in indices)
            prises = [
                courant["prises"][i] for i in indices if courant["etats"][i] == "H"
            ]
            confirme = prises.count("H")
            contraste = sum(k in "FM" for k in prises)
        yield dict(
            **ligne,
            messages_moins_une_heure=recent,
            hors_service_avec_prises_hors_service=confirme,
            hors_service_avec_prise_fonctionnelle=contraste,
        )


if __name__ == "__main__":
    ids = parc(Path("demande/etats22.csv"))
    writer = None
    for row in indicateurs(
        ids, lire_heures(Path(sys.argv[1]), datetime.now(timezone.utc))
    ):
        if writer is None:
            writer = csv.DictWriter(sys.stdout, fieldnames=row.keys(), delimiter=";")
            writer.writeheader()
        writer.writerow(row)
