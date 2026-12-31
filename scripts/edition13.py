"""Ajouter les données de recherche à une édition existante dans une copie locale."""

import sqlite3, sys
from pathlib import Path
from hashlib import sha256
from scripts.echantillons import DOSSIER, lire
from scripts.actualiser12 import ecrire


def index(nom, cle="id"):
    rows = lire(nom + ".csv")
    d = {r[cle]: r for r in rows}
    if len(d) != len(rows):
        raise ValueError(nom)
    return d


def realisations():
    fiches = index("lancements")
    guides = index("reprises")
    tests = index("restaurations")
    groupes = index("epreuves", "famille")
    for k, m in index("metiers").items():
        f = fiches[k]
        if (
            f["niveau"] != "lancement et phase de réalisation"
            or not f["empreinte_fiche"]
        ):
            raise ValueError(k)
        g = guides.get(k, {})
        yield dict(
            **m,
            service=f["service"],
            fiche=f["fiche"],
            sha256=f["empreinte_fiche"],
            phases=f["phases"],
            lancement=f["lancement"],
            depot=f["depot_declare"],
            documentation=g.get("etat", "hors série technique"),
            guide=g.get("guide", ""),
            revision=g.get("revision", ""),
            ressource=tests.get(k, {}).get("source", ""),
            restauration=tests.get(k, {}).get("restauration", "non testée"),
            transfert_metier="non démontré",
            **{a: b for a, b in groupes[m["famille"]].items() if a != "famille"},
        )


def produire(dest):
    api = dest / "v3"
    api.mkdir()
    db = api / "frontiere.sqlite"
    catalogue = {}
    conn = sqlite3.connect(db)
    try:
        with conn:
            for nom, n in dict(
                strictes=40,
                etats13=149,
                lecture13=750,
                extension13=138,
                realisations=115,
                cohorte=50,
                apres365=32,
            ).items():
                rows = (
                    list(realisations())
                    if nom == "realisations"
                    else lire(nom + ".csv")
                )
                if len(rows) != n:
                    raise ValueError(nom)
                champs = list(rows[0])
                if not all(c.isidentifier() for c in champs):
                    raise ValueError(champs)
                path = api / (nom + ".json")
                catalogue[nom] = dict(
                    fichier=path.name,
                    lignes=n,
                    champs=champs,
                    sha256=ecrire(path, rows),
                )
                cols = ",".join(f'"{c}" TEXT NOT NULL' for c in champs)
                conn.execute(f"CREATE TABLE {nom} ({cols})")
                args = ",".join("?" for _ in champs)
                conn.executemany(
                    f"INSERT INTO {nom} VALUES ({args})",
                    [[r[c] for c in champs] for r in rows],
                )
    finally:
        conn.close()
    ecrire(
        api / "index.json",
        dict(
            date="2026-12-28",
            tables=catalogue,
            sqlite=dict(fichier=db.name, sha256=sha256(db.read_bytes()).hexdigest()),
        ),
    )
    page = (DOSSIER / "portail12.html").read_text()
    page = page.replace(
        '<a href="#api">', '<a href="veille.html">Ma veille</a><a href="#api">'
    ).replace(
        '<footer id="api">',
        '<footer id="api"><b>Études · v3</b><a href="v3/index.json">Sept tables JSON</a><a href="v3/frontiere.sqlite" download>Base SQLite</a><a href="v3/etude.txt">Méthode et limites</a>',
    )
    (dest / "index.html").write_text(page)
    (dest / "veille.html").write_bytes((DOSSIER / "veille13.html").read_bytes())
    (api / "etude.txt").write_bytes((DOSSIER / "ETUDE_13.md").read_bytes())


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
