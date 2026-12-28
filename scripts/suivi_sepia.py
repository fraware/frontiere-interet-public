"""Recherche bornée dans les notices BOAMP normalisées, du 3 août au 1er octobre."""
import gzip
import json
import re
import unicodedata
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
from zoneinfo import ZoneInfo

from scripts.correspondances import AVIS, JOUR, RACINE, avis, exporter

FIN = date(2026, 10, 1)
BASE = RACINE / "institutionnel/besoins_publics/historique_boamp"
PLACE = "https://www.marches-publics.gouv.fr/"
ETATS = [
    ("initial", "2026-09-15T12:00", PLACE + "app.php/entreprise/consultation/3049459?orgAcronyme=d2v"),
    ("ulterieur", "2026-09-22T12:00", PLACE + "index.php?id=3049459&orgAcronyme=d2v&page=Entreprise.EntrepriseDemandeTelechargementDce"),
]


def normaliser(s):
    ascii_texte = "".join(c for c in unicodedata.normalize("NFKD", s.casefold())
                          if not unicodedata.combining(c))
    return re.sub("[^a-z0-9]+", " ", ascii_texte).strip()


def indices(ligne):
    """Sélection large à inspecter. Un rapprochement lexical ne relie pas deux marchés."""
    texte = normaliser(" ".join(ligne.get(k) or "" for k in ("id", "acheteur", "objet")))
    motifs = ["26 77392", "sgdsn", "secretariat general de la defense", "sepia",
              "sgdsn bam 2026 12", "11000201100044", "experimenter une demarche d evaluation"]
    return [m for m in motifs if m in texte]


def journee(base, jour):
    chemin = base / jour.strftime("%Y/%m/%Y-%m-%d")
    meta = json.loads(chemin.with_suffix(".json").read_text(encoding="utf-8"))
    archive = chemin.with_suffix(".jsonl.gz").read_bytes()
    if (meta["jour_parution"] != str(jour) or meta["pages_completes"] is not True
            or meta["octets_archive"] != len(archive)
            or sha256(archive).hexdigest() != meta["sha256_archive_gzip"]):
        raise ValueError(f"Archive non conforme {jour}")
    brut = gzip.decompress(archive)
    if sha256(brut).hexdigest() != meta["sha256_octets_decompresses"]:
        raise ValueError(f"Contenu incohérent {jour}")
    lignes = [json.loads(x) for x in brut.splitlines()]
    if (not len(lignes) == meta["avis_distincts"] == meta["avis_recus"]
            or any(x["date_parution"] != str(jour) or not x["id"] for x in lignes)):
        raise ValueError(f"Effectifs ou dates incohérents {jour}")
    return lignes, meta["sha256_archive_gzip"]


def bilan():
    original, _ = avis(RACINE)
    empreintes, candidats, vus = {}, {}, set()
    compte = Counter()
    jour = date.fromisoformat(JOUR)
    while jour <= FIN:
        lignes, empreintes[str(jour)] = journee(BASE, jour)
        for ligne in lignes:
            cle = ligne["id"]
            if cle in vus:
                raise ValueError(f"Identifiant répété {cle}")
            vus.add(cle)
            compte[ligne["etat_avis"]] += 1
            motifs = indices(ligne)
            if motifs:
                candidats[cle] = {"indices": motifs, "notice": ligne}
        jour += timedelta(days=1)
    if candidats[AVIS]["notice"] != original:
        raise ValueError("Écart avec la notice du premier cycle")
    paris = ZoneInfo("Europe/Paris")
    etats = [{"etat": nom, "url": url, "heure_paris": heure,
              "utc": datetime.fromisoformat(heure).replace(tzinfo=paris).astimezone(timezone.utc).isoformat()}
             for nom, heure, url in ETATS]
    return dict(archives=empreintes, total=len(vus), etats=dict(compte), candidats=candidats,
                consultation="SGDSN_BAM_2026_12", place=etats, attribution=None,
                estimation_euros_ht=[60000, 110000],
                archive_heure_paris=datetime.fromisoformat(original["date_limite_reponse"]).astimezone(paris).isoformat())


if __name__ == "__main__":
    print(exporter(bilan()), end="")
