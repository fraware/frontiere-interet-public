"""Relecture des originaux annuels dans les archives TAR.GZ contenant des ZIP de TAR."""

import hashlib, io, sys, tarfile, zipfile, subprocess, re, json
import xml.etree.ElementTree as ET
from pathlib import Path
from scripts.echantillons import lire, ecrire

BASE = "https://echanges.dila.gouv.fr/OPENDATA/BOAMP/FluxHistorique/Boamp_v240/2022/"
SOURCES = {
    "BOAMP-N-AO": "21e77e9e27ae5613f39cca72fc5bc3c41484d150c2bd05439f13aa8750dd5f2a",
    "MAPA-AO": "3dd55e11fae335d95a667bb1d303beef453a0d11f5cf2610e12b94f5c80c140e",
}


def originaux(p, ids):
    p.mkdir(exist_ok=True, parents=True)
    for nom, h in SOURCES.items():
        f = p / (nom + ".tar.gz")
        if not f.exists():
            subprocess.run(
                ["curl", "-fsSL", "--max-time", "300", BASE + f.name, "-o", str(f)],
                check=True,
            )
        with f.open("rb") as b:
            if hashlib.file_digest(b, "sha256").hexdigest() != h:
                raise ValueError(nom)
        with tarfile.open(f, mode="r|gz") as archive:
            for membre in archive:
                if not membre.isfile():
                    continue
                with zipfile.ZipFile(
                    io.BytesIO(archive.extractfile(membre).read())
                ) as z:
                    for sub in z.namelist():
                        with tarfile.open(
                            fileobj=io.BytesIO(z.read(sub)), mode="r|"
                        ) as t:
                            for x in t:
                                k = Path(x.name).stem
                                if k in ids and x.isfile() and x.name.endswith(".xml"):
                                    yield k, t.extractfile(
                                        x
                                    ).read(), BASE + f.name, Path(membre.name).stem


# Transcription manuelle vérifiée dans le texte de la rubrique DONNEES.
EXTRAITS = {
    "22-10424": (
        "2022-02-21",
        "15:00",
        "les plis devront parvenir à destination avant le lundi 21 février 2022 à 15 heures",
    ),
    "22-30015": (
        "2022-04-07",
        "15:00",
        "les plis devront parvenir à destination avant le 07 avril 2022 à 15 heures",
    ),
    "22-39303": (
        "2022-04-05",
        "12:00",
        "la date limite de réception des offres est fixée au 05/04/2022 à 12 h 00",
    ),
    "22-59316": (
        "2022-05-17",
        "12:00",
        "la date limite de réception des offres est fixée au 17 mai 2022 à 12 h 00",
    ),
}


def produire(p):
    ids = {r["avis"]: r for r in lire("indices23.csv") if r["statut"] == "inconnue"}
    dates = {
        r["avis"]: r["date"] for m in range(1, 13) for r in lire(f"boamp_{m:02}_23.csv")
    }
    res = {}
    candidats = []
    for k, b, url, lot in originaux(p, ids):
        r = ET.fromstring(b)
        if (
            k in res
            or r.findtext(".//IDWEB") != k
            or r.findtext(".//DATE_PUBLICATION") != dates[k]
        ):
            raise ValueError(k)
        d = r.findtext(".//DATE_FIN_DIFFUSION") or ""
        if d != ids[k]["diffusion"]:
            raise ValueError((k, d))
        champs = [
            (a.tag, a.text)
            for a in r.iter()
            if a.text and re.search(r"RECEPT_OFFRES|LIMITE|REMISE_OFFRES", a.tag)
        ]
        texte = " ".join(r.find("DONNEES").itertext())
        indices = re.findall(
            r".{0,85}(?:\b2022[-/]\d\d[-/]\d\d|\b\d{1,2}[-./]\d{1,2}[-./](?:2022|22)\b|\b\d{1,2} (?:janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre) 2022).{0,70}",
            " ".join(texte.split()),
            re.I,
        )
        if indices or champs:
            candidats.append([k, champs, indices])
        limite, heure, extrait = EXTRAITS.get(k, ("", "", ""))
        if extrait and (
            extrait not in " ".join(texte.lower().split()) or limite <= dates[k]
        ):
            raise ValueError(k)
        res[k] = dict(
            avis=k,
            limite=limite,
            heure=heure,
            publication=dates[k],
            diffusion=d,
            lot=lot,
            champs=len(champs),
            passages_dates=len(indices),
            sha256=hashlib.sha256(b).hexdigest(),
            archive=url,
        )
    print(len(res), len(candidats), sorted(set(ids) - res.keys())[:8])
    (p / "indices.json").write_text(json.dumps(candidats, ensure_ascii=False))
    if res.keys() != ids.keys():
        raise ValueError("couverture")
    ecrire("formulaires24.csv", [res[k] for k in sorted(res)])


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
