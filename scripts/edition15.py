"""Créer une édition indépendante de la veille courante, avec index et vues SQL."""

from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
import sqlite3, json, sys
from scripts.echantillons import DOSSIER, lire
from scripts.registre15 import corpus


def tables():
    notices = {
        r["id"]: r for r in corpus() + lire("extension13.csv") + lire("suites15.csv")
    }
    classes = {r["id"]: r for r in lire("lecture15.csv")}
    if len(notices) != 1396 or len(classes) != 1336:
        raise ValueError("Couverture modifiée")
    rr = []
    for k, r in sorted(notices.items()):
        q = classes.get(k, {})
        rr.append(
            dict(
                id=k,
                date=r["date"],
                acheteur=r["acheteur"],
                objet=r["objet"],
                serie=(
                    "complément"
                    if q.get("origine") == "complément"
                    else "initiale" if q else "renvoi ou suite"
                ),
                secteur=q.get("secteur", ""),
                classe=q.get("classe", ""),
                motif=q.get("motif", ""),
                stade=q.get("stade", r.get("nature", "")),
                groupe=q.get("groupe", ""),
                procedure=r["procedure"],
                source=r["source"],
                empreinte=q.get("empreinte", r.get("empreinte", "")),
            )
        )
    yield "avis", rr
    for k in (
        "attributions15",
        "formulaires15",
        "calendrier15",
        "actes15",
        "pdf15",
        "technique15",
        "perimetres14",
        "sources14",
        "strictes",
        "suites15",
    ):
        yield k, lire(k + ".csv")


VUES = """
CREATE UNIQUE INDEX identifiant ON avis(id);
CREATE INDEX resultats ON attributions15(avis,lot);
CREATE VIEW decisions AS
SELECT a.avis,a.lot,a.intitule,a.resultat,a.lecture,b.date,b.acheteur,b.serie,b.classe,b.source,
 count(*) AS lignes, group_concat(distinct nullif(a.titulaires,'')) AS noms
FROM attributions15 a JOIN avis b ON a.avis=b.id
GROUP BY a.avis,a.lot,a.resultat,a.lecture;
CREATE VIEW consultations AS
SELECT groupe,min(date) AS premiere_date,count(*) AS publications
FROM avis WHERE serie='initiale' AND stade='consultation' AND classe='signal' AND groupe<>''
GROUP BY groupe;
"""


def produire(dest):
    dest.mkdir(exist_ok=True, parents=True)
    if (dest / "v4").exists():
        raise FileExistsError("Construire dans un dossier neuf")
    with TemporaryDirectory(dir=dest) as tmp:
        v = Path(tmp) / "v4"
        v.mkdir()
        base = v / "frontiere.sqlite"
        meta = {}
        db = sqlite3.connect(base)
        try:
            for nom, rows in tables():
                keys = list(rows[0])
                if not all(c.isidentifier() for c in keys):
                    raise ValueError(nom)
                cols = ",".join(f'"{c}" TEXT NOT NULL' for c in keys)
                db.execute(f"CREATE TABLE {nom} ({cols})")
                args = ",".join("?" for _ in keys)
                db.executemany(
                    f"INSERT INTO {nom} VALUES ({args})",
                    [[r[c] for c in keys] for r in rows],
                )
                raw = json.dumps(
                    rows, ensure_ascii=False, separators=(",", ":")
                ).encode()
                file = v / (nom + ".json")
                file.write_bytes(raw)
                meta[nom] = dict(
                    fichier=file.name,
                    lignes=len(rows),
                    champs=keys,
                    sha256=sha256(raw).hexdigest(),
                )
            db.executescript(VUES)
            if db.execute("pragma integrity_check").fetchone() != ("ok",):
                raise ValueError("Base")
            for view, n in [("decisions", 603), ("consultations", 535)]:
                if db.execute("SELECT count(*) FROM " + view).fetchone() != (n,):
                    raise ValueError(view)
        finally:
            db.close()
        texte = (DOSSIER / "ETUDE_15.md").read_bytes()
        (v / "methode.txt").write_bytes(texte)
        idx = dict(
            version=4,
            edition="2026-12-28",
            limite_suites="2026-12-27",
            tables=meta,
            vues=["decisions", "consultations"],
            sqlite=dict(
                fichier=base.name, sha256=sha256(base.read_bytes()).hexdigest()
            ),
            methode=dict(fichier="methode.txt", sha256=sha256(texte).hexdigest()),
        )
        (v / "index.json").write_text(json.dumps(idx, ensure_ascii=False, indent=2))
        v.rename(dest / "v4")


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
