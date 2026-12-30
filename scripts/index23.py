"""Contrôler les clés, métiers et durées publiées à partir de l’index intégral."""

import sqlite3, sys
from pathlib import Path
from scripts.echantillons import lire


def verifier(p):
    t = lire("offres23.csv")
    c = sqlite3.connect(p.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        c.execute(
            "CREATE TEMP TABLE attendus(cle TEXT PRIMARY KEY,metier TEXT,jours INTEGER)"
        )
        c.executemany(
            "INSERT INTO attendus VALUES(?,?,?)",
            (
                (r["cle"], r["metier"], int(r["jours"]) if r["jours"] else None)
                for r in t
            ),
        )
        n, d = c.execute("""
            WITH controles AS (
            SELECT a.*,o.metier m,r.variantes v,
            CASE WHEN o.nature_date='publication_debut' AND o.date_fin_publication>=o.date_index
            THEN julianday(o.date_fin_publication)-julianday(o.date_index) END delta
            FROM offres o JOIN attendus a ON a.cle=o.cle_enregistrement
            JOIN references_offres r ON r.reference=o.reference)
            SELECT count(*),count(delta) FROM controles WHERE v=1 AND m=metier AND delta IS jours
        """).fetchone()
        if n != len(t) or d != sum(bool(x["jours"]) for x in t):
            raise ValueError((n, d))
        return n, d
    finally:
        c.close()


if __name__ == "__main__":
    print(verifier(Path(sys.argv[1])))
