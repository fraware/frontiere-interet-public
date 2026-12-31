"""Contrôle des créneaux UTC clos, indépendant de la tâche de collecte."""

from datetime import datetime, timezone, timedelta
from pathlib import Path
import hashlib, json, sys
from scripts.irve23 import parc, URL
from scripts.echantillons import DOSSIER, ecrire
from scripts.heures23 import DEBUT
from scripts.reseaux26 import fige
from scripts.parcours26 import suivre, observations

FIN = DEBUT + timedelta(hours=720)
HEURE = timedelta(hours=1)


def verifier(b, h, ids):
    x = json.loads(b)
    t = datetime.fromisoformat(x["fin"])
    if not h <= t < h + HEURE or x.get("source") != URL:
        raise ValueError("créneau ou source")
    if "erreur" in x:
        return dict(etat="erreur de collecte")
    if x["parc"] != hashlib.sha256("\n".join(ids).encode()).hexdigest():
        raise ValueError("parc")
    if len(bytes.fromhex(x["sha256"])) != 32:
        raise ValueError("empreinte")
    for k, c in [
        ("etats", "SHIshiX-"),
        ("prises", "FHM?-"),
        ("moins_une_heure", "01?-"),
    ]:
        if len(x[k]) != len(ids) or set(x[k]) - set(c):
            raise ValueError(k)
    etats = x["etats"]
    frais = [s for s, m in zip(etats, x["moins_une_heure"]) if m == "1"]
    if set(frais) - set("SHI"):
        raise ValueError("fraîcheur incohérente")
    return dict(
        etat="lecture",
        instant=x["fin"],
        recents=len(frais),
        hors_recents=frais.count("H"),
        anciens=sum(s in "shi" for s in etats),
        absents=etats.count("-"),
        flux=x["sha256"],
    )


def journal(rep, fin=FIN, debut=DEBUT):
    ids = parc(DOSSIER / "etats22.csv")
    h = debut
    while h + HEURE <= min(fin, FIN):
        ligne = dict(
            heure=h.isoformat(),
            etat="absent",
            instant="",
            recents="",
            hors_recents="",
            anciens="",
            absents="",
            flux="",
            fichier="",
        )
        f = rep / h.strftime("%Y-%m-%d/%H.jsonl")
        if f.exists():
            b = f.read_bytes()
            ligne["fichier"] = hashlib.sha256(b).hexdigest()
            try:
                ligne.update(verifier(b, h, ids))
            except (ValueError, TypeError, KeyError, AttributeError):
                ligne["etat"] = "invalide"
        yield ligne
        h += HEURE


def figer():
    import tempfile, shutil

    with tempfile.TemporaryDirectory() as d:
        for p in [
            *fige(),
            DOSSIER / "coupes26/2026-12-30/23.jsonl",
            *sorted((DOSSIER / "coupes27").glob("*/*.jsonl")),
        ]:
            q = Path(d) / p.parent.name
            q.mkdir(exist_ok=True)
            shutil.copyfile(p, q / p.name)
        return list(
            journal(Path(d), datetime.fromisoformat("2026-12-31T12:00:00+00:00"))
        )


def surveiller(rep, maintenant):
    h = maintenant.replace(minute=0, second=0, microsecond=0)
    if not DEBUT < h < FIN + 7 * HEURE:
        return
    problemes = []
    for ligne in journal(rep, min(FIN, h), max(DEBUT, min(FIN, h) - 6 * HEURE)):
        print(json.dumps(ligne))
        if ligne["etat"] != "lecture":
            problemes.append(ligne["heure"])
        elif not ligne["recents"]:
            print("::warning::Aucun état récent, vérifier le flux")
    if problemes:
        raise SystemExit("Relevés absents ou invalides " + ", ".join(problemes))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        surveiller(Path(sys.argv[1]), datetime.now(timezone.utc))
    else:
        ecrire("campagne27.csv", figer())
        t = list(observations())
        for p in sorted((DOSSIER / "parcours27").glob("*.json")):
            t.extend(json.loads(p.read_bytes()))
        ecrire("parcours27.csv", list(suivre(t)))
