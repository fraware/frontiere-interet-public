"""Contrôles des montants et concentration par nombre de références."""

import json, gzip, sys
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from statistics import median
from scripts.echantillons import ecrire


def valide(x):
    return (
        len(x) == 14
        and x.isdigit()
        and x != "0" * 14
        and sum(sum(divmod(int(k) * (2 - i % 2), 10)) for i, k in enumerate(x)) % 10
        == 0
    )


def ids(r):
    return sorted(
        "".join(str(t.get("titulaire", t).get("id")).split())
        for t in (r.get("titulaires") or [])
    )


def hhi(seq):
    return round(sum(n * n for n in Counter(seq).values()) * 10000 / len(seq) ** 2, 4)


def calcul(d):
    with gzip.open(d / "selection.gz", "rt") as f:
        a = list(map(json.loads, f))
    lots = []
    for x in ET.parse(d / "ted302920-2020.xml").findall(".//{*}AWARD_CONTRACT"):

        def get(k):
            return x.findtext(".//{*}" + k)

        n = get("LOT_NO")
        ref = "2020012" + n + "00"
        lignes = [
            r
            for r in a
            if r["acheteur"] == "212800882" and str(r["ligne"]["id"]) == ref
        ]
        for r in lignes:
            z = r["ligne"]
            lots.append(
                dict(
                    lot=n,
                    ted=get("OFFICIALNAME"),
                    conclusion=get("DATE_CONCLUSION_CONTRACT"),
                    euros=get("VAL_TOTAL"),
                    national=ref,
                    rang=r["rang"],
                    edition=r["edition"],
                    sirets="|".join(ids(z)),
                    notification=z["dateNotification"],
                    ecart=Decimal(z["montant"]) - Decimal(get("VAL_TOTAL")),
                )
            )
    ecrire("chateaudun37.csv", lots)
    tour = []
    for r in a:
        z = r["ligne"]
        if r["acheteur"] == "200085108" and z["id"].startswith("202222003T0"):
            for i, m in enumerate([z] + z["modifications"]):
                v = m.get("modification", m)
                tour.append(
                    dict(
                        reference=z["id"],
                        edition=r["edition"],
                        rang=r["rang"],
                        position=i,
                        sirets="|".join(ids(z)),
                        date=v.get(
                            "dateNotificationModification" if i else "dateNotification",
                            "",
                        ),
                        montant=v.get("montant", ""),
                    )
                )
    ecrire("touraine37.csv", tour)

    def prix(r, i=0):
        (v,) = [
            Decimal(x["montant"]) for x in tour if x["rang"] == r and x["position"] == i
        ]
        return v

    calculs = []
    for nom, x, y in [
        ("Lot 1, parts", 39035804 + 15220908, 54256712),
        ("Lot 1, avenant", 54256712 + 1841677 + 848437, 56946826),
        ("Hors marché, factures", 859121 + 1353553, 2212674),
        ("Hors marché, OS 4 et 6", 139650 + 1758036, 2212674),
        (
            "Somme avec version basse du lot 2",
            54256712 + 100 * (prix(161492) + prix(6120)),
            100 * prix(654380, 1),
        ),
        (
            "Somme avec version haute du lot 2",
            54256712 + 100 * (prix(1276) + prix(6120)),
            100 * prix(654380, 1),
        ),
    ]:
        calculs.append(
            dict(controle=nom, a_centimes=int(x), b_centimes=int(y), ecart=int(x - y))
        )
    ecrire("ecarts37.csv", calculs)
    groupes = defaultdict(list)
    for r in a:
        z = r["ligne"]
        if r["acheteur"].startswith("21") and str(z.get("codeCPV", "")).startswith(
            "31"
        ):
            b = str(z.get("acheteur.id") or z["acheteur"]["id"])
            b = "".join(b.split())
            if (
                valide(b)
                and z.get("id")
                and "2019" <= str(z.get("dateNotification"))[:4] <= "2025"
            ):
                groupes[b, str(z["id"]).strip(), z["dateNotification"][:10]].append(z)
    par = defaultdict(list)
    retards = defaultdict(list)
    for (b, ref, j), rows in groupes.items():
        variantes = {tuple(ids(r)) for r in rows}
        if len(variantes) != 1:
            continue
        t = next(iter(variantes))
        if len(t) != 1 or not valide(t[0]):
            continue
        par[b[:9]].append(t[0][:9])
        pub = min(
            (
                r["datePublicationDonnees"][:10]
                for r in rows
                if r.get("datePublicationDonnees")
            ),
            default=None,
        )
        if pub:
            lag = (date.fromisoformat(pub) - date.fromisoformat(j)).days
            retards[j[:4]].append(lag)

    def famille(s):
        if s in ("308403955", "956500367", "824484653"):
            return "S"
        if s in ("758200257", "494800196"):
            return "C"
        return s

    out = []
    for b, l in sorted(par.items()):
        if len(l) < 2:
            continue
        g = list(map(famille, l))
        out.append(
            dict(
                acheteur=b,
                n=len(l),
                siren=len(set(l)),
                groupes=len(set(g)),
                initial=hhi(l),
                scenario=hhi(g),
                sonepar=g.count("S"),
                codep=g.count("C"),
            )
        )
    ecrire("concentration37.csv", out)
    ecrire(
        "delais37.csv",
        [
            dict(
                annee=k,
                n=len(v),
                negatifs=sum(i < 0 for i in v),
                mediane_j=median([i for i in v if i >= 0]) if max(v) >= 0 else "",
            )
            for k, v in sorted(retards.items())
        ],
    )
    print(
        len(a),
        len(groupes),
        sum(map(len, par.values())),
        len(par),
        len(out),
        sum(x["initial"] != x["scenario"] for x in out),
    )


if __name__ == "__main__":
    calcul(Path(sys.argv[1]) / "finance")
