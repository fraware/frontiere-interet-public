"""Contrôles en lecture seule des ressources publiques liées aux parcours du cycle 23."""

from scripts.echantillons import lire, ecrire
import sys, hashlib, subprocess, re, html
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree as ET

CIBLES = {
    "oilhi": ("/blog/rss/", "flux", "Extraire les publications sur l’habitat indigne"),
    "data.etat": (
        "/tutoriels/du-budget-%C3%A0-la-donn%C3%A9e-visualis%C3%A9e-dans-superset/",
        "guide",
        "Repérer le tutoriel de tableau de bord budgétaire",
    ),
    "services-web-anct": (
        "https://media.anct.gouv.fr/ressources/2025-03/anct_depliant-ingenerie_2025-1.pdf?VersionId=1741803883780562",
        "brochure",
        "Identifier l’interlocuteur territorial pour une demande d’ingénierie",
    ),
}


def obtenir(url):
    return subprocess.check_output(
        ["curl", "-fsS", "--max-time", "45", "--max-filesize", "5000000", url]
    )


def controle(nom, b):
    if nom == "flux":
        items = ET.fromstring(b).findall("./channel/item")
        liens = {x.findtext("link") for x in items if x.findtext("title")}
        if (
            len(liens) != len(items)
            or not items
            or any(urlsplit(x).hostname != "oilhi.beta.gouv.fr" for x in liens)
        ):
            raise ValueError("flux")
        return str(len(items)) + " publications distinctes"
    if nom == "brochure":
        s = subprocess.check_output(["pdftotext", "-", "-"], input=b).decode()
        if "préfet de département" not in s or "ingénierie sur mesure" not in s:
            raise ValueError("contenu")
        return "Préfet de département, délégué territorial"
    s = html.unescape(re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", b.decode())))
    if not all(
        m in s
        for m in [
            "Du budget à la donnée visualisée dans Superset",
            "enrichissement et création de tableaux de bord",
            "Vidéo",
        ]
    ):
        raise ValueError("tutoriel")
    return "Guide et lien vidéo repérés, lecture vidéo non testée"


def produire(lecture=obtenir):
    for row in lire("parcours23.csv"):
        i = row["id"]
        if i not in CIBLES:
            continue
        href, nom, objectif = CIBLES[i]
        parent = row["cible"]
        url = urljoin(parent, href)
        x = dict(
            service=i,
            objectif=objectif,
            entree=parent,
            cible=url,
            instant=datetime.now(timezone.utc).isoformat(),
            sha_entree="",
            sha_cible="",
            resultat="",
            etat="indéterminé",
        )
        try:
            a = lecture(parent)
            x["sha_entree"] = hashlib.sha256(a).hexdigest()
            if href not in html.unescape(a.decode()):
                raise ValueError("lien absent")
            b = lecture(url)
            x["sha_cible"] = hashlib.sha256(b).hexdigest()
            x.update(resultat=controle(nom, b), etat="contrôlé")
        except (ValueError, ET.ParseError, subprocess.CalledProcessError) as e:
            x["resultat"] = str(e)[:160]
        yield x


if __name__ == "__main__":
    ecrire("parcours24.csv", list(produire()))
