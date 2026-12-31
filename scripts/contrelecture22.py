"""Contrôle séparé des dates par requête SQL et réouverture des deux extrémités."""

from scripts.echantillons import lire, ecrire
from scripts.suivi_sepia import normaliser
from scripts.collecte12 import collecter
from pathlib import Path
import sqlite3, sys, re, json, hashlib
from collections import Counter


def verifier(p):
    db = sqlite3.connect(":memory:")
    db.execute(
        "create table avis (id text primary key,b text,o text,d text,limite text)"
    )
    db.create_function("regexp", 2, lambda exp, x: bool(re.search(exp, x)))
    db.executemany(
        "insert into avis values (?,?,?,?,?)",
        (
            (
                r["id"],
                normaliser(r["acheteur"]),
                normaliser(r["objet"]),
                r["date_parution"],
                r["date_limite_reponse"],
            )
            for r in map(json.loads, (p / "reseaux").open())
        ),
    )
    db.execute("create index paire on avis(b,o,d)")
    t = lire("previsions22.csv")
    rows = db.execute(r"""
 WITH candidats AS (
 SELECT *,row_number() OVER (PARTITION BY b,o ORDER BY d,id) rang FROM avis
 WHERE substr(limite,1,10)>d AND b<>'' AND length(o)>=28
 AND o REGEXP 'assainissement|eau potable|bornes de recharge|eclairage public|reseaux? (electri|de |d |sec|humide)'
 AND o REGEXP 'controle|surveillance|accord cadre|fourniture|reparation|curage|gestion|renouvellement|travaux|exploitation|maintenance|entretien'
 AND o NOT REGEXP '\b(annulation|rectificatif|infructueux|relance)\b')
 SELECT c.id,c.d,coalesce(min(r.d||r.id),'')
 FROM candidats c LEFT JOIN avis r ON r.b=c.b AND r.o=c.o AND substr(r.limite,1,10)>r.d
 AND julianday(r.d)-julianday(c.d) BETWEEN 270 AND 1643
 WHERE c.rang=1 AND c.d<='2022-03-31' GROUP BY c.id
 """).fetchall()
    assert sorted(rows) == sorted(
        (x["avis"], x["date"], x["observe"] + x["retour"]) for x in t
    )
    ids = sorted({x[k] for x in t for k in ("avis", "retour") if x[k]})
    collecter(p / "bo", ids)
    c = Counter()
    ret = []
    for x in t:
        for k, d in [("avis", "date"), ("retour", "observe")]:
            if not x[k]:
                continue
            b = (p / "bo" / (x[k] + ".json")).read_bytes()
            r = json.loads(b)
            h = hashlib.sha256(b).hexdigest()
            assert (r["idweb"], r["dateparution"][:10]) == (x[k], x[d])
            if k == "avis":
                assert h == x["sha256"]
            else:
                ret.append(dict(avis=x[k], sha256=h))
            assert db.execute(
                "select b,o from avis where id=?", (x[k],)
            ).fetchone() == (normaliser(r["nomacheteur"]), normaliser(r["objet"]))
            c[k, r["nature"]] += 1
    print(len(rows), c)
    ecrire("retours22.csv", ret)


if __name__ == "__main__":
    verifier(Path(sys.argv[1]))
