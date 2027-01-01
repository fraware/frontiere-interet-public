"""Contrôle contradictoire du sous-ensemble public par requête SQLite."""

import csv, gzip, sqlite3, sys, hashlib, json
from pathlib import Path
from scripts.echantillons import lire
from scripts.energie36 import temoin, regrouper
from scripts.puissance36 import puissance
from scripts.mesures36 import postes, technique
from scripts.dossiers36 import lignes, conflits, concentration, couts


def sql(rows):
    db = sqlite3.connect(":memory:")
    db.execute("create table t(n,p,c,a,b,s real,w integer,f,i)")
    db.executemany("insert into t values(?,?,?,?,?,?,?,?,?)", rows)
    try:
        return db.execute("""
        with ok as (
         select distinct n,p,c,a,b,w from t
         where w>0 and w<>'' and s<>'' and b>a and p<>'' and c<>''
         and abs(unixepoch(b)-unixepoch(a)-s)<=1
        ), voisins as (
         select *, max(b) over(partition by n,p,c order by a,b,w rows between unbounded preceding and 1 preceding) preced,
         lead(a) over(partition by n,p,c order by a,b,w) suiv from ok
        )
        select n,p,c,count(*),sum(w) from voisins
        where (preced is null or preced<=a) and (suiv is null or suiv>=b)
        group by n,p,c order by n,p,c
        """).fetchall()
    finally:
        db.close()


def verifier(d):
    for x in lire("pieces36.csv"):
        if hashlib.sha256((d / x["piece"]).read_bytes()).hexdigest() != x["sha256"]:
            raise ValueError(x["piece"])
    with gzip.open(d / "transactions.csv.gz", "rt") as f:
        it = csv.reader(f)
        next(it)
        rows = list(it)
    t = lire("energie36.csv")
    if sql(rows) != [
        (x["reseau"], x["borne"], x["prise"], int(x["conserve"]), int(x["wh"]))
        for x in t
        if int(x["conserve"])
    ]:
        raise ValueError("SQL")
    for nom, donnees in [
        ("energie", regrouper(rows)),
        ("puissance", puissance(rows)),
        ("temoin", temoin(d)),
        ("reprises", technique(d)),
        ("postes", postes(d)),
        ("touraine", lignes(d / "finance")),
        ("ecarts", conflits(d / "finance")),
        ("concentration", concentration(d / "finance")),
        ("instruction", couts(d / "finance")),
    ]:
        if lire(nom + "36.csv") != [{k: str(v) for k, v in x.items()} for x in donnees]:
            raise ValueError(nom)
        print(nom, "conforme")


if __name__ == "__main__":
    verifier(Path(sys.argv[1]))
