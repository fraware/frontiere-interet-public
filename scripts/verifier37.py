"""Recalcul par jointures et fenêtres SQL, sans appel au filtre de bornes37."""

import sqlite3, json, gzip, csv, sys, hashlib
from pathlib import Path
from datetime import datetime
from scripts.echantillons import lire


def sql(d):
    c = sqlite3.connect(":memory:")
    c.executescript("""
 create table s(id text primary key,p,prise,a int,b int,motif);
 create table t(n,a int,b int,w int);
 create table zone(z primary key,n);
 create table mesure(id,k,t int,d int,v int,retard real);
 """)
    c.executemany(
        "insert into s values(?,?,?,?,?,?)", csv.reader((d / "sessions.csv").open())
    )
    c.executemany(
        "insert into zone values(?,?)",
        [
            (r[0].split("*")[4], r[1])
            for r in list(csv.reader((d / "chargeAreas.csv").open()))[1:]
        ],
    )
    c.executemany(
        "insert into t values(?,?,?,?)",
        [
            (n[:-2], a, b, w)
            for n, _, a, b, w in csv.reader((d / "transactions.csv").open())
        ],
    )
    with gzip.open(d / "profils.gz", "rt") as f:
        c.executemany(
            "insert into mesure values(?,?,?,?,?,?)",
            (
                (i, k, t, s, w, datetime.fromisoformat(h).timestamp() - t - s)
                for i, arr in map(json.loads, f)
                for k, (t, s, w, h) in enumerate(arr)
            ),
        )
    c.executescript("""
 create table valides as
 with points as (
 select *,substr(p,15,length(p)-20) zcode,substr(p,-3,1) place,
 max(b) over(partition by p order by a,id rows between unbounded preceding and 1 preceding) prec,
 lead(a) over(partition by p order by a,id) suiv from s
 ), v as (
 select *,lag(t+d) over(partition by id order by k) fin,
 lag(v,1,0) over(partition by id order by k) ancien from mesure
 ), ea as (
 select id,min(t) a,max(t+d) b,max(v) w,max(retard) attente,
 case when max(case when k>0 then (v-ancien)*18-110*d else 0 end)<=0 then max(v)-min(v) else 0 end robuste
 from v group by id having min(retard)>=0 and min(d)>0 and min(v-ancien)>=0 and max(coalesce(abs(t-fin),0))=0
 ), tx as (select n,a,b,w from t group by n,a,b,w having count(*)=1)
 select p,id,w,attente,robuste,iif(place='2',3,22) puissance
 from points join ea using(id,a,b) join zone on z=zcode join tx using(n,a,b,w)
 where coalesce(prec,0)<=a and coalesce(suiv,b)>=b and w>0
 and motif not in ('Power Outage','Start Error') and w*18<=5*puissance*(b-a)
 and a>=unixepoch('2017-03-31 22:00:00') and b<=unixepoch('2017-05-31 22:00:00');
 """)
    n = c.execute("select count(distinct p) from s").fetchone()[0]
    for x in lire("service37.csv"):
        w = "robuste" if "hors" in x["plafond"] else "w"
        u = "puissance" if x["plafond"] == "par position" else "22"
        a = c.execute(
            f"""select {w}*3.6/{u},{w},p from valides where attente<=? and {w}>0 order by 1 desc""",
            (1e10 if x["delai_s"] == "libre" else int(x["delai_s"]),),
        ).fetchall()
        pct = 100 * sum(r[0] for r in a[int(x["erreurs_max"]) :]) / (n * 61 * 86400)
        if (len(a), sum(r[1] for r in a), len({r[2] for r in a}), round(pct, 7)) != (
            int(x["sessions"]),
            int(x["wh"]),
            int(x["points_contributeurs"]),
            float(x["minimum_pct"]),
        ):
            raise ValueError((len(a), pct, x))
    print("Recalcul SQL conforme", n)


def sites(d):
    """Contrôler les sites retenus par la distance angulaire en coordonnées cartésiennes."""
    import math, xlrd

    def xyz(a, b):
        x, y = map(math.radians, (a, b))
        return math.cos(x) * math.cos(y), math.cos(x) * math.sin(y), math.sin(x)

    positions = {}
    for x in csv.DictReader(
        (d / "statique.csv").open(encoding="utf-8-sig"), delimiter=";"
    ):
        if x["id_pdc_local"]:
            positions[x["id_station_local"]] = xyz(
                *map(float, x["coordonneesxy"].split(","))
            )
    sheet = xlrd.open_workbook(next(d.glob("*2019*.xls"))).sheet_by_index(0)
    pts = {r[1]: r[9:11] for r in map(sheet.row_values, range(1, sheet.nrows))}
    zones = {
        x[0]: x[6:8][::-1] for x in list(csv.reader((d / "chargeAreas.csv").open()))[1:]
    }
    for f, k in [("sites37.csv", "site"), ("zones37.csv", "site17")]:
        for x in lire(f):
            if not x[k]:
                continue
            u = xyz(
                *map(
                    lambda v: float(str(v).replace(",", ".").strip()),
                    (
                        zones[x["zone"]]
                        if k == "site17"
                        else pts[x["points19"].split("|")[0]]
                    ),
                )
            )
            ds = sorted(
                (12742000 * math.asin(math.dist(u, v) / 2), s)
                for s, v in positions.items()
            )
            if (
                ds[0][1] != x[k]
                or ds[1][0] <= 50
                or abs(ds[0][0] - float(x["metres"])) > 0.00501
            ):
                raise ValueError(x)
    print("Distances conformes")


if __name__ == "__main__":
    d = Path(sys.argv[1])
    for k, v in json.loads((d / "sources.json").read_text()).items():
        if hashlib.sha256((d / k).read_bytes()).hexdigest() != v["sha256"]:
            raise ValueError(k)
    sql(d / "irve")
    sites(d / "irve")
