"""Rejeu économique des règles du cycle 30 sur les seules fenêtres évaluables."""

from decimal import Decimal
import sys
from pathlib import Path
from scripts.echantillons import lire, ecrire
from scripts.rares27 import predictions, METHODES


def gains(t):
    base = {x["avis"]: x for x in lire("base26.csv")}
    if len({x["avis"] for x in t}) != len(t):
        raise ValueError("avis répété")
    ret = [base[x["avis"]]["retours"] for x in t if int(x["y"])]
    if not all(ret) or len(set(ret)) != len(ret):
        raise ValueError("retour répété")
    annees = sorted({x["ouverture"][:4] for x in t})
    for an in ["ensemble", *annees]:
        u = [x for x in t if an == "ensemble" or x["ouverture"].startswith(an)]
        n = len(u)
        positifs = sum(int(x["y"]) for x in u)
        for cout in (10, 20, 30):
            for m in (*METHODES, "tous"):
                selection = [
                    x for x in u if m == "tous" or Decimal(str(x[m])) * 1000 > cout
                ]
                detectes = sum(int(x["y"]) for x in selection)
                frais = len(selection) * cout
                net = 1000 * detectes - frais
                yield dict(
                    annee=an,
                    methode=m,
                    cout=cout,
                    n=n,
                    positifs=positifs,
                    alertes=len(selection),
                    detectes=detectes,
                    inutiles=len(selection) - detectes,
                    manques=positifs - detectes,
                    frais=frais,
                    net=net,
                    net_sans_un_succes=net - 1000 if detectes else "",
                    gain_equilibre=round(frais / detectes, 2) if detectes else "",
                )


if __name__ == "__main__":
    t = list(predictions(Path(sys.argv[1])))
    if [{k: str(v) for k, v in x.items()} for x in t] != lire("rares27.csv"):
        raise ValueError("rejeu")
    ecrire("gains31.csv", list(gains(t)))
