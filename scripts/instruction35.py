"""Chronométrer l'affichage, la lecture et la décision sur copie locale, sans issue future."""

from pathlib import Path
import json, re, time, sys, hashlib
from datetime import datetime, timezone
from scripts.echantillons import lire


def fiche(p):
    data = json.loads(p.read_bytes())
    if data["total_count"] != 1:
        raise ValueError(p)
    x = data["results"][0]
    if x["idweb"] != p.stem:
        raise ValueError(p)
    a = next(x for x in lire("alertes23.csv") if x["ancre"] == p.stem)
    if a["derniere"] != x["dateparution"]:
        raise ValueError(p)
    infos = json.dumps(json.loads(x["donnees"]), ensure_ascii=False)
    return dict(
        avis=p.stem,
        publication=x["dateparution"],
        acheteur=x["nomacheteur"],
        objet=x["objet"],
        nature=x["nature_libelle"],
        echeance_estimee=a["cible"],
        indices=re.findall(
            ".{0,15}(?:duree|durée|recondu|mois|renouvel).{0,60}", infos, re.I
        )[:5],
    )


def lancer(d, sortie, profil):
    with sortie.open("x") as out:
        for p in sorted(d.glob("*.json")):
            f = fiche(p)
            horodatage = datetime.now(timezone.utc).isoformat()
            debut = time.monotonic_ns()
            print(json.dumps(f, ensure_ascii=False), flush=True)
            note = input(
                "Vérifier ou suspendre la prévision et justifier le choix > "
            ).strip()
            temps = time.monotonic_ns() - debut
            if len(note) < 15:
                raise ValueError("motif insuffisant")
            print(
                json.dumps(
                    dict(
                        avis=p.stem,
                        profil=profil,
                        debut=horodatage,
                        ns=temps,
                        motif=note,
                        sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                    ),
                    ensure_ascii=False,
                ),
                file=out,
                flush=True,
            )


if __name__ == "__main__":
    lancer(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
