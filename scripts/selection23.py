"""Prévoir un retour après le 1er janvier 2024, sans écarter les séries sans retour."""

from scripts.retours21 import series
from scripts.echantillons import lire, ecrire
from scripts.suivi_sepia import normaliser
from datetime import date, timedelta
from pathlib import Path
import json, sys, tempfile

D = date(2024, 1, 1)
FIN = date(2026, 9, 30)


def prevoir(passe):
    # Les attributs utilisés ici sont antérieurs à la coupure.
    dernier = passe[-1]
    if len(passe) < 2:
        return "une seule date", None
    intervalle = (dernier - passe[-2]).days
    if not 270 <= intervalle <= 1643:
        return "intervalle hors domaine", None
    cible = dernier + timedelta(days=intervalle)
    if cible - timedelta(days=90) < D or cible + timedelta(days=90) > FIN:
        return "fenêtre incomplète", None
    return "alerte", cible


def rejouer(groupes, mode):
    for _, g in sorted(groupes.items()):
        g.sort(key=lambda x: (x["date_parution"], x["id"]))
        dates = sorted({date.fromisoformat(r["date_parution"]) for r in g})
        passe = [d for d in dates if d < D]
        if not passe:
            continue
        motif, cible = prevoir(passe)
        futur = next((d for d in dates if d >= D), None)

        def ident(d):
            return next((r["id"] for r in g if r["date_parution"] == str(d)), "")

        yield dict(
            mode=mode,
            ancre=ident(passe[-1]),
            derniere=passe[-1],
            precedente=passe[-2] if len(passe) > 1 else "",
            motif=motif,
            cible=cible or "",
            observe=futur or "",
            retour=ident(futur),
            succes=int(bool(cible and futur and abs((futur - cible).days) <= 90)),
        )


def produire(p):
    correction = {
        x["avis"]: x for m in range(1, 13) for x in lire(f"boamp_{m:02}_23.csv")
    }
    aggregate = []
    for mode in ("ancien", "strict", "large"):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "eligibilite"
            with f.open("w") as h:
                for x in map(json.loads, (p / "reseaux").open()):
                    if x["id"] in correction:
                        if not int(correction[x["id"]][mode]):
                            continue
                        # Sentinelle d'inclusion locale. Aucune échéance imputée dans les prévisions.
                        x["date_limite_reponse"] = "9999-12-31"
                    print(json.dumps(x), file=h)
            t = list(rejouer(series(f), mode))
        if mode == "strict":
            ecrire("alertes23.csv", [r for r in t if r["cible"]])
            ecrire(
                "abstentions23.csv",
                [
                    dict(ancre=r["ancre"], motif=r["motif"], retour=r["retour"])
                    for r in t
                    if not r["cible"]
                ],
            )
        for regle in ("intervalle", "annuelle", "aucune"):
            n = ok = ret = 0
            for r in t:
                futur = r["observe"]
                ret += bool(futur)
                c = (
                    r["cible"]
                    if regle == "intervalle"
                    else (
                        r["derniere"] + timedelta(days=365)
                        if regle == "annuelle"
                        else None
                    )
                )
                if not c or not D + timedelta(days=90) <= c <= FIN - timedelta(days=90):
                    continue
                n += 1
                ok += bool(futur and abs((futur - c).days) <= 90)
            aggregate.append(
                dict(
                    mode=mode,
                    regle=regle,
                    series=len(t),
                    retours=ret,
                    alertes=n,
                    abstentions=len(t) - n,
                    succes=ok,
                    precision=round(ok / n, 6) if n else "",
                    rappel=round(ok / ret, 6) if ret else "",
                )
            )
    ecrire("selection23.csv", aggregate)


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
