"""Rejeu des tranches réelles, avec bornes de fraîcheur par préfixe."""

from scripts.ruptures25 import ruptures, fige
from scripts.heures23 import lire_heures, indicateurs
from scripts.irve23 import parc
from scripts.echantillons import ecrire, DOSSIER
from datetime import datetime
import tempfile, shutil
from pathlib import Path


def series():
    with tempfile.TemporaryDirectory() as d:
        for p in [*fige(), DOSSIER / "coupes26/2026-12-30/23.jsonl"]:
            q = Path(d) / p.parent.name
            q.mkdir(exist_ok=True)
            shutil.copyfile(p, q / p.name)
        return list(
            lire_heures(Path(d), datetime.fromisoformat("2026-12-30T23:06:00+00:00"))
        )


def recouper(ids, rows):
    precedent = None
    for x in rows:
        if "erreur" in x:
            precedent = None
            continue
        if precedent:
            dt = (
                datetime.fromisoformat(x["fin"])
                - datetime.fromisoformat(precedent["fin"])
            ).total_seconds()
            if 0 < dt <= 5400:
                for k in sorted(set(i[:5] for i in ids)):
                    ii = [i for i, j in enumerate(ids) if j[:5] == k]
                    doubles = [
                        i
                        for i in ii
                        if all(
                            y["moins_une_heure"][i] == "1" and y["etats"][i] == "H"
                            for y in (precedent, x)
                        )
                    ]
                    yield dict(
                        debut=precedent["fin"],
                        fin=x["fin"],
                        prefixe=k,
                        secondes=dt,
                        parc=len(ii),
                        deux_H_recents=len(doubles),
                        messages_distincts_min=len(doubles) if dt >= 3600 else 0,
                        deux_H_prise_confirme=sum(
                            all(y["prises"][i] == "H" for y in (precedent, x))
                            for i in doubles
                        ),
                    )
        precedent = x


if __name__ == "__main__":
    ids = parc(DOSSIER / "etats22.csv")
    rows = series()
    for nom, f in [
        ("ruptures", ruptures),
        ("reseaux", indicateurs),
        ("intervalles", recouper),
    ]:
        ecrire(nom + "26.csv", list(f(ids, rows)))
