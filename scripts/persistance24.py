"""Ne compter une persistance que sur des créneaux contigus observés."""

from scripts.heures23 import lire_heures, indicateurs
from scripts.irve23 import parc
from scripts.echantillons import ecrire
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import sys


def serie(ids, rows):
    previous = None
    couverture = 0
    suivis = [0] * len(ids)
    silences = [0] * len(ids)
    for x in rows:
        d = datetime.fromisoformat(x["fin"])
        if previous is not None and d <= previous:
            raise ValueError("ordre des heures")
        erreur = "erreur" in x
        compare = (
            previous is not None
            and (d - previous).total_seconds() <= 5400
            and not erreur
        )
        if not compare:
            suivis = [0] * len(ids)
            silences = [0] * len(ids)
        couverture = couverture + 1 if compare else int(not erreur)
        previous = None if erreur else d
        bilan = dict(
            fin=x["fin"],
            statut=x.get("erreur", "relevé"),
            effectif=len(ids),
            recents_1h="",
            service_24h="",
            hors_24h="",
            indetermines="",
            hors_sur_2_coupes="",
            hors_sur_6_coupes="",
            sans_message_1h_sur_6_coupes="",
            borne_basse="",
            borne_haute="",
        )
        if not erreur:
            c = Counter(x["etats"])
            for i, (etat, frais) in enumerate(
                zip(x["etats"], x["moins_une_heure"], strict=True)
            ):
                # Exiger un message récent pour chaque constat de persistance.
                suivis[i] = suivis[i] + 1 if etat == "H" and frais == "1" else 0
                silences[i] = silences[i] + 1 if frais in "0-" else 0
            bilan.update(
                recents_1h=x["moins_une_heure"].count("1"),
                service_24h=c["S"],
                hors_24h=c["H"],
                indetermines=len(ids) - c["S"] - c["H"],
                borne_basse=round(c["S"] / len(ids), 6),
                borne_haute=round(1 - c["H"] / len(ids), 6),
            )
            for k, n, v in [
                ("hors_sur_2_coupes", 2, suivis),
                ("hors_sur_6_coupes", 6, suivis),
                ("sans_message_1h_sur_6_coupes", 6, silences),
            ]:
                if n <= couverture:
                    bilan[k] = sum(j >= n for j in v)
        yield bilan


if __name__ == "__main__":
    ids = parc(Path("demande/etats22.csv"))
    rows = list(lire_heures(Path(sys.argv[1]), datetime.fromisoformat(sys.argv[2])))
    ecrire("reseaux24.csv", list(indicateurs(ids, rows)))
    ecrire("persistance24.csv", list(serie(ids, rows)))
