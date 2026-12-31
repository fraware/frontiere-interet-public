"""Assembler une édition autonome sans service distant ni données personnelles de diagnostic."""

from pathlib import Path
import sqlite3
import sys
import json
from scripts.echantillons import DOSSIER


def assembler(dossier):
    fichier = dossier / "frontiere.sqlite"
    if not fichier.is_file():
        raise FileNotFoundError(fichier)
    db = sqlite3.connect(fichier.as_uri() + "?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    try:
        queries = [
            "SELECT * FROM repertoire ORDER BY operation",
            "SELECT * FROM cohorte ORDER BY construction",
            "SELECT * FROM avis_annuels WHERE classement='retenu' ORDER BY date DESC,id",
            "SELECT b.*,c.variantes_a,c.variantes_b,c.siren_commun FROM bilan_paires b JOIN controle_paires c USING(paire) ORDER BY b.paire",
        ]
        tables = [[dict(r) for r in db.execute(q)] for q in queries]
    finally:
        db.close()
    html = (
        (DOSSIER / "explorer.html")
        .read_text(encoding="utf-8")
        .replace(
            "__DONNEES__",
            json.dumps(tables, ensure_ascii=False).replace("<", "\\u003c"),
        )
    )
    (dossier / "index.html").write_text(html, encoding="utf-8")
    for nom in ("diagnostic.html", "couts.html"):
        texte = (
            (DOSSIER.parent / "site_frontiere" / nom)
            .read_text(encoding="utf-8")
            .replace('href="releve.html"', 'href="index.html"')
            .replace("La relève</a>", "Répertoire</a>")
        )
        (dossier / nom).write_text(texte, encoding="utf-8")


if __name__ == "__main__":
    assembler(Path(sys.argv[1]).resolve())
