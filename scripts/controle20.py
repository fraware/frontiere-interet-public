"""Relecture par identifiant de l'entité et des établissements mentionnés."""

from scripts.annuaire19 import (
    API,
    adresses,
    normal,
    cle,
    valide,
    lire_api,
    lire,
    ecrire,
    charger,
)
from pathlib import Path
import sys


def produire(p):
    rows = lire("recoupement20.csv")
    bo = charger(p / "bo", {x["avis"] for x in rows})
    out = []
    for r in rows:
        s = r["proposition"] or (
            r["siren_decp"] if r["etat"].startswith("candidat") else ""
        )
        if not s:
            continue
        url = API + s
        response, h = lire_api(p / ("s" + s), url)
        sites = set()
        nom_ok = False
        statut = ""
        a = {
            (cp, normal(v))
            for n, cp, v in adresses(bo[r["avis"]])
            if n == r["nom"] and cp and v
        }
        for z in response.get("results", []):
            if z["siren"] != s or not valide(s):
                continue
            statut = z.get("etat_administratif")
            nom_ok = cle(r["nom"]) in [
                cle(z.get(k)) for k in ("nom_raison_sociale", "nom_complet", "sigle")
            ]
            for t in [z["siege"]] + z.get("matching_etablissements", []):
                if not t:
                    continue
                rue = normal(
                    " ".join(
                        t.get(k) or ""
                        for k in ("numero_voie", "type_voie", "libelle_voie")
                    )
                )
                x = t.get("siret") or ""
                if (t.get("code_postal"), rue) in a and x.startswith(s) and valide(x):
                    sites.add(x)
        out.append(
            {
                **{k: r[k] for k in ("avis", "lot", "contrat", "offre", "nom")},
                "siren": s,
                "nom_concordant": int(nom_ok),
                "statut": statut,
                "sites": " | ".join(sorted(sites)),
                "url": url,
                "sha256": h,
            }
        )
    return out


if __name__ == "__main__":
    ecrire("controle20.csv", produire(Path(sys.argv[1])))
