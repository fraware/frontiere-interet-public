"""Recomptage indépendant par jointures SQL et montants en centimes."""

import sqlite3, csv, sys
from decimal import Decimal
from pathlib import Path
from scripts.echantillons import lire


def verifier(p):
    db = sqlite3.connect(":memory:")
    db.create_function("centimes", 1, lambda s: int(Decimal(s) * 100))
    for nom in ("day27", "cch27", "ct27", "aus27"):
        with (p / nom).open(newline="") as f:
            lignes = csv.reader(f)
            cles = next(lignes)
            if not all(k.isidentifier() and k.isascii() for k in cles):
                raise ValueError(nom)
            db.execute(
                f"create table {nom} (" + ",".join(f'"{c}" text' for c in cles) + ")"
            )
            db.executemany(
                f"insert into {nom} values (" + ",".join("?" * len(cles)) + ")", lignes
            )
    q = {
        "austin": """SELECT rf_doc_cd||'|'||rf_doc_dept_cd||'|'||rf_doc_id, count(*),sum(centimes(amount))
    FROM aus27 a JOIN ct27 b ON a.rf_doc_cd=b.doc_cd AND a.rf_doc_id=b.doc_id
    AND a.rf_doc_dept_cd=b.doc_dept_cd AND a.vend_cust_cd=b.vend_cust_cd AND a.lgl_nm=b.lgl_nm
    WHERE cvl_chk_sta_dv='Paid' AND substr(chk_eft_iss_dt,1,4)='2025' GROUP BY 1""",
        "chicago": """SELECT contract_number,count(*),sum(centimes(amount)) FROM day27 a
    JOIN cch27 b ON a.contract_number=b.purchase_order_contract_number AND a.vendor_name=b.vendor_name
    WHERE a.voucher_number IN (SELECT voucher_number FROM day27 GROUP BY 1 HAVING count(*)=1)
    AND a.check_date='12/31/2025' AND b.revision_number='0' AND b.vendor_id<>''
    AND substr(b.approval_date,1,10)<='2025-12-31' GROUP BY 1""",
    }
    for nom, sql in q.items():
        t = lire(nom + "27.csv")
        v = sorted(
            (k, len(g), int(sum(Decimal(x["montant_usd"]) for x in g) * 100))
            for k in set(x["contrat"] for x in t)
            for g in [[x for x in t if x["contrat"] == k]]
        )
        if sorted(db.execute(sql)) != v:
            raise ValueError(nom)
        print(nom, len(v), "contrats concordants")
    db.close()


if __name__ == "__main__":
    verifier(Path(sys.argv[1]))
