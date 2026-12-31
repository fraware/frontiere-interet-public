"""Calendrier hors échantillon de retours à libellé constant. Une voix par série."""

from pathlib import Path
import sys, json, hashlib
from datetime import date
from scripts.echantillons import lire, ecrire
from scripts.durees21 import cible
from scripts.collecte12 import collecter


def mois(d):
    return {
        int(d[k]) * n
        for k, n in [("DUREE_AN", 12), ("DUREE_MOIS", 1)]
        if str(d.get(k, "")).isdigit()
    }


def analyser(o):
    a = o.get("ACCORD_CADRE") or {}
    g = mois(a) | mois(o.get("DUREE_DELAI") or {})
    l = (o.get("LOTS") or {}).get("LOT", [])
    if isinstance(l, dict):
        l = [l]
    locaux = [mois(x) for x in l]
    r = (
        (o.get("CARACTERISTIQUES") or {}).get("RECONDUCTIONS")
        or a.get("RECONDUCTIONS")
        or {}
    )
    n = (
        r.get("NB_RECONDUCTIONS", r.get("NB_RECONDUCTIONS_MAX"))
        if isinstance(r, dict)
        else None
    )
    n = int(n) if str(n).isdigit() else None
    multi = "OUI" in (o.get("DIV_EN_LOTS") or {}) or bool(l)
    v = g.union(*locaux)
    if multi and (not l or any(len(m) != 1 for m in locaux)):
        motif = "lots incomplets"
    elif len(v) != 1:
        motif = "durées divergentes" if v else "durée absente"
    elif not 12 <= min(v) <= 48:
        motif = "durée hors fenêtre"
    elif r and n is None:
        motif = "reconduction non chiffrée"
    else:
        motif = "calendrier"
    m = min(v) if motif == "calendrier" else None
    return dict(
        lots=len(l),
        alloti=int(multi),
        durees=" ".join(map(str, sorted(v))),
        reconductions=n if n is not None else "",
        motif=motif,
        base=m or "",
        prolongee=(m * (1 + (n or 0)) if m and m * (1 + (n or 0)) <= 48 else ""),
    )


def produire(p):
    t = lire("previsions22.csv")
    collecter(p, [x["avis"] for x in t])
    pred = []
    for x in t:
        b = (p / (x["avis"] + ".json")).read_bytes()
        q = json.loads(b)
        if (
            q["idweb"] != x["avis"]
            or q["dateparution"][:10] != x["date"]
            or hashlib.sha256(b).hexdigest() != x["sha256"]
        ):
            raise ValueError(x["avis"])
        s = analyser(json.loads(q["donnees"])["OBJET"])
        d = date.fromisoformat(x["date"])
        dates = {k: str(cible(d, s[k])) if s[k] else "" for k in ("base", "prolongee")}
        pred.append(
            dict(
                avis=x["avis"],
                publication=d,
                **s,
                cible_initiale=dates["base"],
                cible_prolongee=dates["prolongee"],
                retour=x["retour"],
                observe=x["observe"],
            )
        )
    ecrire("contrats24.csv", pred)
    scores = []
    for periode in ("ensemble", "2019-2020", "2021-2022"):
        for champ in ("tous", "communs", "lots", "options"):
            u = [
                x
                for x in pred
                if (
                    periode == "ensemble"
                    or (periode == "2019-2020") == (x["publication"].year <= 2020)
                )
                and (
                    champ == "tous"
                    or x["prolongee"]
                    and (
                        champ == "communs"
                        or (champ == "lots" and x["alloti"])
                        or (champ == "options" and x["reconductions"])
                    )
                )
            ]
            for regle in ("base", "prolongee", "36", "48"):
                for j in (30, 90, 180):
                    erreurs = []
                    for x in u:
                        m = int(regle) if regle.isdigit() else x[regle]
                        if m:
                            erreurs.append(
                                abs(
                                    (
                                        date.fromisoformat(x["observe"])
                                        - cible(x["publication"], m)
                                    ).days
                                )
                                if x["observe"]
                                else None
                            )
                    ok = sum(d is not None and d <= j for d in erreurs)
                    retour = sum(bool(x["observe"]) for x in u)
                    scores.append(
                        dict(
                            periode=periode,
                            champ=champ,
                            regle=regle,
                            jours=j,
                            series=len(u),
                            retours=retour,
                            alertes=len(erreurs),
                            succes=ok,
                            precision=round(ok / len(erreurs), 6) if erreurs else "",
                            rappel=round(ok / retour, 6) if retour else "",
                        )
                    )
    ecrire("scores24.csv", scores)


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
