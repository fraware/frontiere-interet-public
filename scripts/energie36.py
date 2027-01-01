"""Rejeu sur les transactions d'origine, sans conserver de badge ni de client."""

import csv, json, hashlib, sys, re, gzip
from collections import defaultdict, Counter
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from scripts.echantillons import lire, ecrire


def heures(x):
    return datetime.strptime(x.split(" (")[0], "%a %b %d %Y %H:%M:%S GMT%z").astimezone(
        timezone.utc
    )


def extraire(d):
    for k, m in json.loads((d / "amara.json").read_text()).items():
        if not k.endswith(".csv"):
            continue
        f = d / k
        if hashlib.sha256(f.read_bytes()).hexdigest() != m["sha256"]:
            raise ValueError(k)
        with f.open(encoding="utf-8-sig", newline="") as h:
            rows = csv.reader(h, delimiter=";")
            head = next(rows)
            for i, r in enumerate(rows, 2):
                if len(r) != len(head):
                    raise ValueError(i)
                if "transactions-" in k:
                    a, b = map(heures, [r[7], r[13]])
                    reseau, p, c, s, w = "Bélib", r[3], r[5], r[19], r[20]
                else:
                    if r[0] != "Travail":
                        continue
                    a, b = [
                        (
                            datetime.fromisoformat(x).astimezone(timezone.utc)
                            if x
                            else None
                        )
                        for x in (r[4], r[6])
                    ]
                    reseau, p, c, s, w = "SAP travail", r[2], r[3], r[9], r[14]
                yield [
                    reseau,
                    p,
                    c,
                    a.isoformat() if a else "",
                    b.isoformat() if b else "",
                    s,
                    w,
                    f.name,
                    i,
                ]


def regrouper(rows):
    groupes = defaultdict(list)
    for n, p, c, *x in rows:
        groupes[n, p, c].append(x)
    for (n, p, c), v in sorted(groupes.items()):
        z = Counter()
        seen = set()
        intervalles = []
        for a, b, s, w, _, _ in v:
            if not all((p, c, a, b, s, w)):
                z["incomplet"] += 1
                continue
            t = (datetime.fromisoformat(b) - datetime.fromisoformat(a)).total_seconds()
            if t <= 0 or abs(t - float(s)) > 1 or int(w) < 0:
                z["incoherent"] += 1
                continue
            if (a, b, int(w)) in seen:
                z["double"] += 1
                continue
            seen.add((a, b, int(w)))
            if int(w) == 0:
                z["nul"] += 1
                continue
            intervalles.append((a, b, int(w)))
        avant = ""
        t = sorted(intervalles)
        for i, (a, b, w) in enumerate(t):
            if a < avant or (i + 1 < len(t) and t[i + 1][0] < b):
                z["chevauchement"] += 1
            else:
                z["conserve"] += 1
                z["wh"] += w
            avant = max(avant, b)
        yield dict(
            reseau=n,
            borne=p,
            prise=c,
            lignes=len(v),
            **{
                k: z[k]
                for k in (
                    "incomplet",
                    "incoherent",
                    "double",
                    "nul",
                    "chevauchement",
                    "conserve",
                    "wh",
                )
            },
        )


def temoin(d):
    f = d / "irve/Caltech.json"
    if f.exists():
        if (
            hashlib.sha256(f.read_bytes()).hexdigest()
            != json.loads((d / "amara.json").read_bytes())["irve/Caltech.json"][
                "sha256"
            ]
        ):
            raise ValueError(f)
        a = json.loads(f.read_bytes())["_items"]
        noms = {
            x["nom"][:-7].replace("T", "-")
            for x in json.load(open(d / "acn/selection.json"))
        }
        a = [
            {
                k: x[k]
                for k in (
                    "sessionID",
                    "stationID",
                    "connectionTime",
                    "disconnectTime",
                    "kWhDelivered",
                )
            }
            for x in a
            if re.sub(r"[_ :.]+", "-", x["sessionID"]) in noms
        ]
        (d / "acn/resumes.json").write_text(json.dumps(a, indent=2))
    else:
        a = json.loads((d / "acn/resumes.json").read_text())
    ref = defaultdict(list)
    for x in a:
        ref[re.sub(r"[_ :.]+", "-", x["sessionID"])].append(x)
    for ligne in json.loads((d / "acn/selection.json").read_bytes()):
        x = dict(
            session=ligne["nom"],
            point="-".join(ligne["nom"].split("-")[:4]),
            sha256=ligne["sha256"],
        )
        sid = x["session"][:-7].replace("T", "-")
        z = ref[sid]
        if len(z) != 1:
            raise ValueError(sid)
        y = z[0]
        if y["stationID"] != x["point"]:
            raise ValueError(sid)
        p = d / "acn" / x["session"]
        if hashlib.sha256(p.read_bytes()).hexdigest() != x["sha256"]:
            raise ValueError(p)
        with gzip.open(p, "rt") as f:
            rows = list(csv.DictReader(f))
        debut = parsedate_to_datetime(y["connectionTime"])
        fin = parsedate_to_datetime(y["disconnectTime"])
        val = [r for r in rows if debut <= datetime.fromisoformat(r[""]) <= fin]
        x["pic_kwh"] = max(
            float(r["Energy Delivered (kWh)"])
            for r in val
            if r["Energy Delivered (kWh)"]
        )
        yield dict(
            courant_positif=sum(
                float(r["Charging Current (A)"]) > 0
                for r in val
                if r["Charging Current (A)"]
            ),
            session=x["session"][:-7],
            borne=x["point"],
            debut=debut.isoformat(),
            fin=fin.isoformat(),
            kwh=y["kWhDelivered"],
            pic_kwh=x["pic_kwh"],
            ecart_wh=round(1000 * (float(x["pic_kwh"]) - y["kWhDelivered"]), 3),
            lignes=len(val),
            couples=sum(
                bool(r["Power (kW)"] and r["Charging Current (A)"]) for r in val
            ),
            actives=sum(
                float(r["Power (kW)"]) > 0 and float(r["Charging Current (A)"]) > 0
                for r in val
                if r["Power (kW)"] and r["Charging Current (A)"]
            ),
        )


if __name__ == "__main__":
    d = Path(sys.argv[1])
    v = list(extraire(d))
    with gzip.open(d / "transactions.csv.gz", "wt", newline="") as f:
        out = csv.writer(f)
        out.writerow(
            "reseau borne prise debut_utc fin_utc secondes wh fichier ligne".split()
        )
        out.writerows(v)
    ecrire("energie36.csv", list(regrouper(v)))
    ecrire("temoin36.csv", list(temoin(d)))
