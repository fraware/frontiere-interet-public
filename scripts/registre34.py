"""Relecture des décisions et jointure indépendante des décaissements par SQL."""

from pathlib import Path
from decimal import Decimal
import csv, hashlib, sqlite3, sys, re
from xml.etree import ElementTree
from scripts.echantillons import lire, ecrire
from scripts.paiements27 import austin


def controler(d):
    t, _ = austin(d)
    if [{k: str(v) for k, v in x.items()} for x in t] != lire("austin27.csv"):
        raise ValueError("version Austin")
    db = sqlite3.connect(":memory:")
    for tab in ("ct27", "aus27"):
        with (d / tab).open(newline="") as f:
            src = csv.reader(f)
            cols = next(src)
            if not all(re.fullmatch("[a-z0-9_]+", k) for k in cols):
                raise ValueError("colonnes")
            db.execute(f"create table {tab} ({','.join(cols)})")
            db.executemany(f"insert into {tab} values ({','.join('?'*len(cols))})", src)
    db.create_function("cents", 1, lambda s: int(Decimal(s) * 100))
    lignes = db.execute(
        """select doc_cd||'|'||doc_dept_cd||'|'||doc_id, c.vend_cust_cd,c.lgl_nm,count(*),sum(cents(amount)),min(chk_eft_iss_dt),max(chk_eft_iss_dt)
    from ct27 c join aus27 a on (c.doc_cd,c.doc_dept_cd,c.doc_id,c.vend_cust_cd,c.lgl_nm) =
    (a.rf_doc_cd,a.rf_doc_dept_cd,a.rf_doc_id,a.vend_cust_cd,a.lgl_nm)
    where cvl_chk_sta_dv='Paid' and substr(chk_eft_iss_dt,1,4)='2025' group by 1,2,3 order by 1"""
    ).fetchall()
    db.close()
    if sum(x[3] for x in lignes) != len(t):
        raise ValueError("effectifs")
    for k, i, n, c, s, a, b in lignes:
        rows = [x for x in t if x["contrat"] == k]
        if len(rows) != c or sum(x["montant_usd"] * 100 for x in rows) != s:
            raise ValueError(k)
        yield dict(
            pays="US",
            cle=k,
            acheteur="Austin",
            entreprise=n,
            identifiant=i,
            source="austin27.csv",
            cadre="comptable municipal",
            nature="Paid · litige inconnu",
            devise="USD",
            centimes=s,
            lignes=c,
            premier=a[:10],
            dernier=b[:10],
        )


def registre(d):
    t = []
    for x in lire("justice33.csv"):
        p = d / "justice" / x["membre"].replace("/", "_")
        if hashlib.sha256(p.read_bytes()).hexdigest() != x["sha256"]:
            raise ValueError(p)
        texte = "".join("".join(ElementTree.parse(p).getroot().itertext()).split())
        if x["montant"].removesuffix(",00") not in texte.replace(".", "") or Decimal(
            x["montant"].replace(",", ".")
        ) * 100 != int(x["centimes"]):
            raise ValueError(x["dossier"])
        t.append(
            dict(
                pays="FR",
                cle=x["tribunal"] + "-" + x["dossier"],
                acheteur=x["acheteur"],
                entreprise=x["entreprise"],
                identifiant="",
                source="justice33.csv",
                cadre="décision juridictionnelle",
                nature=x["qualification"],
                devise="EUR",
                centimes=x["centimes"],
                lignes=1,
                premier=x["date_paiement"],
                dernier=x["date_paiement"],
            )
        )
    t.extend(controler(d / "austin"))
    if len(t) != len({a["cle"] for a in t}) or len(t) != 54:
        raise ValueError("couverture")
    return t


if __name__ == "__main__":
    ecrire("registre34.csv", registre(Path(sys.argv[1])))
