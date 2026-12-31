"""Conserver séparément les résultats nationaux et les anciens formulaires européens."""

from scripts.avis12 import liste
from scripts.echantillons import lire, ecrire
from scripts.registre15 import charger
from scripts.suivi_sepia import normaliser
from pathlib import Path
import json, sys


def nationaux(d, noms_lus):
    a = json.loads(d["donnees"])

    def ligne(forme, lot="", noms="", issue="à relire", date="", ref=""):
        return dict(
            avis=d["idweb"],
            format=forme,
            lot=lot,
            reference=ref,
            date_attribution=date,
            titulaires=noms,
            lecture=issue,
            source=d["url_avis"],
        )

    if "FNSimple" in a:
        t = normaliser(a["FNSimple"]["attribution"].get("attributionMarche", ""))
        if t.startswith("cet avis a ete declare sans suite"):
            yield ligne("FNSimple", issue="sans suite")
        elif t.startswith("cet avis a ete declare infructueux"):
            yield ligne("FNSimple", issue="infructueux")
        elif d["idweb"] == "26-87420" and all(
            m in t for m in ["gruau le mans", "26123", "08 09 26"]
        ):
            yield ligne(
                "FNSimple",
                noms="Gruau Le Mans",
                issue="lecture du texte",
                date="2026-09-08",
                ref="26123",
            )
        else:
            codes = noms_lus[d["idweb"]].split("~")
            for i, noms in enumerate(codes, 1):
                if any(normaliser(n) not in t for n in noms.split(" | ")):
                    raise ValueError((d["idweb"], noms))
                lot = (
                    str(i)
                    if len(codes) > 1
                    else {"26-66769": "1", "26-72066": "2"}.get(d["idweb"], "")
                )
                if noms in ("sans suite", "infructueux"):
                    yield ligne("FNSimple", lot, issue=noms)
                else:
                    yield ligne("FNSimple", lot, noms, "lecture du texte")
    elif "MAPA" in a:
        b = a["MAPA"]["attribution"]["attribution"]
        for x in liste(b.get("lotMarche", b)):
            res = x["resultat"]
            noms = " | ".join(
                p["PersonneMorale"]
                for p in liste(res.get("attribue", {}).get("titulaire"))
                if p.get("PersonneMorale")
            )
            yield ligne(
                "MAPA",
                x.get("numLot", ""),
                noms,
                (
                    "titulaire déclaré"
                    if noms
                    else "sans suite" if "sansSuite" in res else "à relire"
                ),
            )
    elif "DSP" in a:
        for x in liste(a["DSP"]["attribution"]["attribution"]["lotMarche"]):
            b = x.get("attributionOui", {})
            n = b.get("titulaire", {}).get("adresse", {}).get("nomOfficiel", "")
            yield ligne(
                "DSP",
                noms=n,
                issue="titulaire déclaré" if n else "à relire",
                date=b.get("dateAttribution", ""),
            )
    elif (
        d["idweb"] == "23-157263"
        and "20230100Pce Services"
        in a["RENSEIGNEMENTS_COMPLEMENTAIRES"]["RENS_COMPLEMENT"]
    ):
        yield ligne(
            "ancien",
            noms="Pce Services",
            issue="lecture du texte",
            date="2023-11-08",
            ref="20230100",
        )
    elif "ATTRIBUTION" in a:
        for x in liste(
            (a["ATTRIBUTION"] or {}).get("DECISION", a["ATTRIBUTION"] or {})
        ) or [{}]:
            noms = " | ".join(
                p["DENOMINATION"]
                for p in liste(x.get("TITULAIRE"))
                if p.get("DENOMINATION")
            )
            etat = (
                "titulaire déclaré"
                if noms
                and ("ATTRIBUE" in x or "ATTRIBUE_PAR_LOTS_MARCHES" in a["ATTRIBUTION"])
                else (
                    "sans suite"
                    if "SANS_SUITE" in x
                    else "infructueux" if "INFRUCTUEUX" in x else "à relire"
                )
            )
            yield ligne(
                "ancien",
                x.get("NUM_LOT", ""),
                noms,
                etat,
                x.get("RENSEIGNEMENT", {}).get("DATE_ATTRIBUTION", ""),
                x.get("NUM_MARCHE", ""),
            )
    else:
        raise ValueError(d["idweb"])


def construire(rep):
    noms_lus = {r["avis"]: r["ordre_des_lots"] for r in lire("noms15.csv")}
    lignes = lire("lecture15.csv") + lire("suites15.csv")
    attendus = {r["id"]: r["empreinte"] for r in lignes}
    data = charger(rep, attendus)
    eforms = {r["avis"] for r in lire("attributions15.csv")}
    for k, d in sorted(data.items()):
        if d["empreinte"] != attendus[k]:
            raise ValueError(k)
        if d["nature"] == "ATTRIBUTION" and k not in eforms:
            yield from nationaux(d, noms_lus)


if __name__ == "__main__":
    ecrire("formulaires15.csv", list(construire(Path(sys.argv[1]))))
