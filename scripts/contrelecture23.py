"""Rejeu SQL de la sélection avec ensembles de dates et absence explicite de retour."""

import json, re, sqlite3, sys
from pathlib import Path
from scripts.suivi_sepia import normaliser
from scripts.echantillons import lire, ecrire
from scripts.collecte12 import collecter
from hashlib import sha256


def verifier(p):
    db = sqlite3.connect(":memory:")
    db.execute(
        "create table avis (id text primary key,b text,o text,d text,valide integer)"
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
                int((r["date_limite_reponse"] or "")[:10] > r["date_parution"]),
            )
            for r in map(json.loads, (p / "reseaux").open())
        ),
    )
    for m in range(1, 13):
        for r in lire(f"boamp_{m:02}_23.csv"):
            db.execute(
                "update avis set valide=? where id=?", (int(r["strict"]), r["avis"])
            )
    db.executescript(r"""
 CREATE TEMP TABLE adm AS SELECT b,o,d,min(id) id FROM avis WHERE valide=1 AND b<>'' AND length(o)>=28
 AND o REGEXP 'assainissement|eau potable|bornes de recharge|eclairage public|reseaux? (electri|de |d |sec|humide)'
 AND o REGEXP 'controle|surveillance|accord cadre|fourniture|reparation|curage|gestion|renouvellement|travaux|exploitation|maintenance|entretien'
 AND o NOT REGEXP '\b(annulation|rectificatif|infructueux|relance)\b' GROUP BY b,o,d;
 CREATE INDEX cle ON adm(b,o,d);
 """)
    a = db.execute("""
 WITH avant AS (SELECT *, row_number() over(partition by b,o order by d desc) rang FROM adm WHERE d<'2024-01-01'),
 positions AS (SELECT x.id, x.d, y.id precedent, julianday(x.d)-julianday(y.d) j, (select min(d||id) from adm z where z.b=x.b and z.o=x.o and z.d>='2024-01-01') suite FROM avant x LEFT JOIN avant y ON x.b=y.b AND x.o=y.o AND y.rang=2 WHERE x.rang=1)
 SELECT id,precedent,coalesce(substr(suite,11),''),case when j between 270 and 1643 and julianday(d)+j between julianday('2024-01-01')+90 and julianday('2026-09-30')-90 then date(julianday(d)+j) else '' end FROM positions
 """).fetchall()
    reference = lire("alertes23.csv") + lire("abstentions23.csv")
    assert sorted((x[0], x[2], x[3]) for x in a) == sorted(
        (x["ancre"], x["retour"], x.get("cible", "")) for x in reference
    )
    ids = sorted({v for r in a if r[3] for v in r[:3] if v})
    collecter(p / "bo", ids)
    t = []
    for k in ids:
        raw = (p / "bo" / (k + ".json")).read_bytes()
        d = json.loads(raw)
        assert d["idweb"] == k and d["nature"] == "APPEL_OFFRE"
        assert db.execute("select b,o,d from avis where id=?", (k,)).fetchone() == (
            normaliser(d["nomacheteur"]),
            normaliser(d["objet"]),
            d["dateparution"][:10],
        )
        t.append(dict(avis=k, date=d["dateparution"], sha256=sha256(raw).hexdigest()))
    ecrire("pieces23.csv", t)
    ecrire(
        "sequences23.csv",
        [
            dict(avant=x[1], ancre=x[0], retour=x[2], cible=x[3])
            for x in sorted(a)
            if x[3]
        ],
    )


if __name__ == "__main__":
    verifier(Path(sys.argv[1]))
