"""Comparer le recensement figé aux droits et déclencheurs du dépôt courant."""

from pathlib import Path
from scripts.echantillons import lire, ecrire
import hashlib, re

OLD = "github.repository == 'fraware/frontiere-institut-interet-public'"
NEW = "github.repository == 'fraware/frontiere-interet-public'"
RACINE = Path(".github/workflows")


def revue():
    for a in lire("maintenance27.csv"):
        f = a["fichier"]
        # Version historique remplacée par une collecte sans fusion au cycle 30.
        chemin = RACINE / f
        if f == "collecte-besoins-publics.yml":
            chemin = Path("demande/collecte-besoins-publics28.yml")
        s = chemin.read_text()
        write = bool(re.search(r":\s*write\b", s))
        cron = bool(re.search(r"^\s*-\s*cron\s*:", s, re.M))
        if (write, cron) != (
            bool(int(a["droits_ecriture"])),
            bool(int(a["programmation"])),
        ):
            raise ValueError(f)
        if write:
            if OLD not in s:
                raise ValueError(f)
            motif = (
                "publication"
                if f in ("ci.yml", "conservation-boamp-versions.yml")
                else (
                    "entretien de branches"
                    if f.startswith(("nettoyer", "hygiene"))
                    else "écriture ou proposition automatique"
                )
            )
            action = "condition historique conservée"
        else:
            if OLD in s or NEW not in s or "workflow_dispatch:" not in s:
                raise ValueError(f)
            motif = "lecture et dépôt de résultats temporaires"
            action = "calendrier et commande manuelle" if cron else "commande manuelle"
            if (
                not cron
                and NEW + " && github.event_name == 'workflow_dispatch'" not in s
            ):
                raise ValueError(f)
        yield dict(
            fichier=f,
            decision=action,
            motif=motif,
            sha256=hashlib.sha256(s.encode()).hexdigest(),
        )


if __name__ == "__main__":
    ecrire("procedures28.csv", list(revue()))
