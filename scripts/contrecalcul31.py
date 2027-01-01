"""Relecture indépendante avec pandas 2.2.3 des sources et des règles économiques."""

import sys
from pathlib import Path
import pandas as pd
from scripts.echantillons import DOSSIER


def controle(rep):
    i = "id_pdc_itinerance"
    s = pd.read_csv(
        rep / "qstatique", dtype=str, usecols=[i, "code_insee_commune", "nom_operateur"]
    ).set_index(i, verify_integrity=True)
    q = pd.read_csv(
        rep / "bdynamique",
        dtype=str,
        usecols=[i, "horodatage", "etat_pdc", "occupation_pdc"],
    ).set_index(i, verify_integrity=True)
    s = s.join(q)
    s["heure"] = pd.to_datetime(s.horodatage, format="mixed", utc=True)
    s["region"] = s.code_insee_commune.str.match("^(75|77|78|9[1-5])")
    s["operateur"] = s.nom_operateur.eq("Bouygues Energies & Services")
    s["apres"] = s.heure.ge("2026-12-31 13:00:00+00:00")
    s["frais"] = s.heure.between(
        "2027-01-01 09:41:10+00:00", "2027-01-01 10:41:10+00:00"
    )
    for x in pd.read_csv(DOSSIER / "temoins31.csv", sep=";").itertuples():
        y = s[(s.region == (x.zone == "IDF")) & (s.operateur == bool(x.meme_operateur))]
        if (len(y), y.heure.count(), y.apres.sum(), y.frais.sum()) != (
            x.points,
            x.presents,
            x.apres_13h,
            x.recents,
        ):
            raise ValueError(x)
    cible = s[s.region & s.operateur].index
    for reference, national in [("qdynamique", "dyn31"), ("bdynamique", "bnational")]:

        def selection(nom):
            a = pd.read_csv(rep / nom, dtype=str, keep_default_na=False)
            return a[a[i].isin(cible)].sort_values(i).reset_index(drop=True)

        a, b = selection(reference), selection(national)
        pd.testing.assert_frame_equal(a, b)
        if len(a) != 2823 or a.etat_pdc.ne("en_service").any():
            raise ValueError(reference)
    t = pd.read_csv(DOSSIER / "rares27.csv", sep=";")
    for r in pd.read_csv(DOSSIER / "gains31.csv", sep=";").itertuples():
        u = t if r.annee == "ensemble" else t[t.ouverture.str.startswith(str(r.annee))]
        a = u if r.methode == "tous" else u[u[r.methode] > r.cout / 1000]
        if (len(a), a.y.sum(), (a.y * 1000 - r.cout).sum()) != (
            r.alertes,
            r.detectes,
            r.net,
        ):
            raise ValueError(r)


if __name__ == "__main__":
    controle(Path(sys.argv[1]))
