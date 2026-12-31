"""Joindre des lignes de décaissement aux contrats en conservant la granularité locale."""

import csv, hashlib, sys, subprocess
from collections import Counter
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlencode
from scripts.echantillons import ecrire


def charger(p, nom, jeu, filtres, h):
    ville = "cityofchicago" if nom in ("day27", "cch27") else "austintexas"
    url = f"https://data.{ville}.gov/resource/{jeu}.csv?" + urlencode(filtres)
    f = p / nom
    if not f.exists():
        subprocess.run(
            ["curl", "-fsSL", "--max-time", "90", url, "-o", str(f)], check=True
        )
    b = f.read_bytes()
    if hashlib.sha256(b).hexdigest() != h:
        raise ValueError("édition différente " + nom)
    with f.open(newline="") as src:
        t = list(csv.DictReader(src))
    if len(t) >= int(filtres.get("$limit", 1000)):
        raise ValueError("pagination")
    return t, dict(fichier=nom, url=url, sha256=h, n=len(t))


def chicago(p):
    t, m = charger(
        p,
        "day27",
        "s4vu-giwb",
        {
            "$where": "check_date='12/31/2025' AND contract_number is not null AND voucher_number is not null",
            "$order": "voucher_number DESC,contract_number,amount",
            "$limit": 5000,
        },
        "2e7115de00432b21e17db7748b5000119fc102ae5473676a66766f9540c676e4",
    )
    ids = sorted({x["contract_number"] for x in t if x["contract_number"].isdigit()})
    c, n = charger(
        p,
        "cch27",
        "rsxa-ify5",
        {
            "$where": "purchase_order_contract_number in ("
            + ",".join(map(repr, ids))
            + ")",
            "$select": "purchase_order_contract_number,vendor_name,vendor_id,revision_number,start_date,end_date,approval_date,contract_pdf",
            "$order": "purchase_order_contract_number,revision_number",
            "$limit": 5000,
        },
        "4a967dc12c761e98dd49bcfaa51e3a286e5b14800b53f4a093cb3db495826859",
    )
    nb = Counter(x["voucher_number"] for x in t)
    out = []
    for x in t:
        k = x["contract_number"]
        if not k.isdigit() or nb[x["voucher_number"]] != 1:
            continue
        u = [
            a
            for a in c
            if a["purchase_order_contract_number"] == k
            and a["vendor_name"] == x["vendor_name"]
            and a["revision_number"] == "0"
        ]
        if len(u) != 1 or not u[0]["vendor_id"]:
            continue
        a = u[0]
        if not a["approval_date"] or a["approval_date"][:10] > "2025-12-31":
            continue
        out.append(
            dict(
                contrat=k,
                bon=x["voucher_number"],
                fournisseur=a["vendor_id"],
                nom=x["vendor_name"],
                date="2025-12-31",
                montant_usd=Decimal(x["amount"]),
                approbation=a["approval_date"][:10],
                lien_initial=a["contract_pdf"],
            )
        )
    return out, [m, n]


def austin(p):
    c, m = charger(
        p,
        "ct27",
        "84ih-p28j",
        {
            "$where": "doc_cd='CT'",
            "$select": "doc_cd,doc_dept_cd,doc_id,doc_vers_no,vend_cust_cd,lgl_nm,efbgn_dt,efend_dt",
            "$order": "doc_dept_cd,doc_id,vend_cust_cd",
        },
        "bc77506ba32668c1859ae96236eea4e87adfdd71e386101ef8ab365b69ab4617",
    )
    t, n = charger(
        p,
        "aus27",
        "8c6z-qnmj",
        {
            "$where": "rf_doc_cd='CT' AND cvl_chk_sta_dv='Paid' AND chk_eft_iss_dt >= '2025-01-01T00:00:00.000' AND chk_eft_iss_dt < '2026-01-01T00:00:00.000'",
            "$select": "rf_doc_cd,rf_doc_dept_cd,rf_doc_id,vend_cust_cd,lgl_nm,chk_eft_iss_dt,rfed_doc_id,amount,cvl_chk_sta_dv,rfed_doc_cd,rfed_doc_dept_cd,rfed_vend_ln_no,rfed_comm_ln_no,rfed_actg_ln_no",
            "$order": "chk_eft_iss_dt,rfed_doc_id,rf_doc_id,rfed_actg_ln_no",
            "$limit": 50000,
        },
        "f74c92641c82089a0269916ed535e12e1a297d1d9a5be7374fdceb1bb26115c1",
    )

    def cle(x, prefixe):
        return tuple(x[prefixe + s] for s in ("doc_cd", "doc_dept_cd", "doc_id")) + (
            x["vend_cust_cd"],
            x["lgl_nm"],
        )

    index = {cle(x, ""): x for x in c}
    if len(index) != len(c):
        raise ValueError("contrat ambigu")
    out = []
    vus = set()
    for x in t:
        k = cle(x, "rf_")
        if not all(k) or k not in index:
            continue
        a = index[k]
        if x["cvl_chk_sta_dv"] != "Paid" or x["chk_eft_iss_dt"][:4] != "2025":
            raise ValueError("statut")
        ident = "|".join(
            x["rfed_" + s]
            for s in (
                "doc_cd",
                "doc_dept_cd",
                "doc_id",
                "vend_ln_no",
                "comm_ln_no",
                "actg_ln_no",
            )
        )
        if (k, ident) in vus:
            raise ValueError(ident)
        vus.add((k, ident))
        out.append(
            dict(
                contrat="|".join(k[:3]),
                version=a["doc_vers_no"],
                ligne=ident,
                fournisseur=k[3],
                nom=k[4],
                date=x["chk_eft_iss_dt"][:10],
                montant_usd=Decimal(x["amount"]),
                statut=x["cvl_chk_sta_dv"],
                debut=a["efbgn_dt"][:10],
                fin=a["efend_dt"][:10],
            )
        )
    return out, [m, n]


if __name__ == "__main__":
    docs = []
    for f in (chicago, austin):
        t, d = f(Path(sys.argv[1]))
        docs.extend(d)
        ecrire(f.__name__ + "27.csv", t)
        print(
            f.__name__,
            len(t),
            len(set(x["contrat"] for x in t)),
            sum(x["montant_usd"] for x in t),
        )
    ecrire("comptes27.csv", docs)
