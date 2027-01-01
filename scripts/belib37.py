"""Rapprochement de sites, sans postuler la continuité des équipements."""

import csv, json, sys, hashlib, unicodedata, re, math, gzip
from collections import Counter, defaultdict
from pathlib import Path
from datetime import datetime
from scripts.energie36 import heures
from scripts.echantillons import ecrire


def preparer(src, d):
    csv.field_size_limit(5000000)
    for k, m in json.loads((src / "historiques.json").read_text()).items():
        if hashlib.sha256((src / k).read_bytes()).hexdigest() != m["sha256"]:
            raise ValueError(k)
    with (
        (d / "sessions.csv").open("w") as f,
        gzip.open(d / "profils.gz", "wt") as g,
        (d / "transactions.csv").open("w") as h,
    ):
        for mois, sep in [("April", ","), ("Mai", ";")]:
            with (src / f"irve/chargeRecords_{mois}.csv").open() as t:
                for r in csv.DictReader(t, delimiter=sep):
                    csv.writer(f).writerow(
                        [
                            r[k]
                            for k in (
                                "_id",
                                "chargePointSupervisedRef",
                                "plugSupervisedRef",
                                "startDate",
                                "stopDate",
                                "stopReason",
                            )
                        ]
                    )
            with (src / f"irve/meterValues_per_chargeRecord_{mois}.csv").open() as t:
                for r in csv.DictReader(t):
                    v = [
                        [int(x[k]["$numberLong"]) for k in ("ts", "d", "v")]
                        + [x["createDate"]["$date"]]
                        for x in json.loads(r["meterValues"])
                    ]
                    print(json.dumps([r["_id"], v]), file=g)
            with (src / f"irve/transactions-data-{mois}.csv").open(
                encoding="utf-8-sig"
            ) as t:
                for r in list(csv.reader(t, delimiter=";"))[1:]:
                    csv.writer(h).writerow(
                        [
                            r[3],
                            r[5],
                            int(heures(r[7]).timestamp()),
                            int(heures(r[13]).timestamp()),
                            r[20],
                        ]
                    )


def norm(s):
    s = s.translate(str.maketrans("’‐‑–—", "     "))
    words = re.findall(
        "[A-Z0-9]+",
        unicodedata.normalize("NFKD", s.upper()).encode("ascii", "ignore").decode(),
    )
    return " ".join(
        {"R": "RUE", "BD": "BOULEVARD", "AV": "AVENUE", "PL": "PLACE"}.get(w, w)
        for w in words
    )


def distance(x, y):
    a, b, c, d = map(math.radians, (*x, *y))
    return 12742000 * math.asin(
        math.sqrt(
            math.sin((c - a) / 2) ** 2
            + math.cos(a) * math.cos(c) * math.sin((b - d) / 2) ** 2
        )
    )


def adresse(num, rue):
    return norm(re.sub(r"\.0$", "", str(num)) + " " + rue)


def sites(d):
    import xlrd

    def ancien(an, i):
        t = xlrd.open_workbook(next(d.glob("*" + an + "*.xls"))).sheet_by_index(0)
        a = {}
        for j in range(1, t.nrows):
            r = t.row_values(j)
            try:
                xy = tuple(float(str(n).replace(",", ".")) for n in r[i : i + 2])
            except ValueError:
                xy = None
            if xy and not (48 < xy[0] < 49 and 2 < xy[1] < 3):
                xy = None
            a.setdefault((r[0], adresse(*r[3:5]), xy), []).append(r[1])
        return a

    avant = ancien("2016", 11)
    ancien19 = ancien("2019", 9)
    multiplicite = Counter(k[0] for k in ancien19)
    actuel = defaultdict(list)
    for r in csv.DictReader(
        (d / "statique.csv").open(encoding="utf-8-sig"), delimiter=";"
    ):
        if r["id_station_local"] and r["id_pdc_local"]:
            adr = norm(re.split(r"\b75\d{3}\b", r["adresse_station"])[0])
            actuel[
                r["id_station_local"],
                adr,
                tuple(map(float, r["coordonneesxy"].split(","))),
            ].append(r["id_pdc_local"])
    areas = list(csv.reader((d / "chargeAreas.csv").open()))[1:]
    out = []
    for (s, a, xy), p in ancien19.items():
        candidates = sorted((distance(xy, k[2]), k) for k in actuel) if xy else []
        matches = [k for k in actuel if k[1] == a]
        ok = (
            multiplicite[s] == 1
            and len(p) == 3
            and len(matches) == 1
            and xy
            and distance(xy, matches[0][2]) <= 50
            and sum(v <= 50 for v, k in candidates) == 1
        )
        out.append(
            dict(
                station19=s,
                adresse=a,
                points19="|".join(p),
                stations16="|".join(k[0] for k in avant if k[1] == a),
                zones17="|".join(r[0] for r in areas if adresse(*r[2:4]) == a),
                adresses_actuelles="|".join(k[0] for k in matches),
                proche=candidates[0][1][0] if candidates else "",
                metres=round(candidates[0][0], 2) if candidates else "",
                **{
                    "dans_" + str(m): sum(v <= m for v, k in candidates) if xy else ""
                    for m in (25, 50, 100)
                },
                variantes_identifiant=multiplicite[s],
                site=matches[0][0] if ok else "",
                points_candidats="|".join(actuel[matches[0]]) if ok else "",
            )
        )
    ecrire("sites37.csv", out)
    zones = []
    for r in areas:
        a = adresse(*r[2:4])
        xy = tuple(float(v or 0) for v in r[6:8][::-1])
        valid = 48 < xy[0] < 49 and 2 < xy[1] < 3
        near = sorted((distance(xy, k[2]), k) for k in actuel) if valid else []
        matches = [k for k in actuel if k[1] == a]
        old = [x for x in out if x["adresse"] == a]
        same = (
            len(matches) == 1
            and valid
            and distance(xy, matches[0][2]) <= 50
            and sum(v <= 50 for v, k in near) == 1
        )
        zones.append(
            dict(
                zone=r[0],
                adresse=a,
                station19="|".join(x["station19"] for x in old),
                site19="|".join(x["site"] for x in old if x["site"]),
                adresse_actuelle="|".join(k[0] for k in matches),
                metres=(
                    round(distance(xy, matches[0][2]), 2)
                    if valid and len(matches) == 1
                    else ""
                ),
                dans_50=sum(v <= 50 for v, k in near) if valid else "",
                site17=matches[0][0] if same else "",
                points="|".join(actuel[matches[0]]) if same else "",
            )
        )
    ecrire("zones37.csv", zones)
    print(len(avant), len(ancien19), len(actuel), sum(bool(x["site"]) for x in out))


if __name__ == "__main__":
    d = Path(sys.argv[1]) / "irve"
    if len(sys.argv) > 2:
        preparer(Path(sys.argv[2]), d)
    sites(d)
