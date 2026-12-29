"""Contrôle additionnel des 281 mentions. Ne modifie jamais les identités source."""

from scripts.identites18 import (
    adresses,
    cle,
    voie,
    valide,
    charger,
    collecter,
    lire,
    ecrire,
)
from pathlib import Path
import json, sys, hashlib, time, subprocess, re
from urllib.parse import quote
from collections import Counter

API = "https://recherche-entreprises.api.gouv.fr/search?q="


def empreinte(b):
    return hashlib.sha256(b).hexdigest()


def lire_api(p, url):
    if not p.exists():
        time.sleep(0.28)
        if subprocess.call(
            ["curl", "-fsSL", "--max-time", "35", "--retry", "1", url, "-o", str(p)]
        ):
            return {}, ""
    b = p.read_bytes()
    return json.loads(b), empreinte(b)


def normal(s):
    return re.sub(
        r"\b(all|av|bd|rte)\b",
        lambda m: {"all": "allee", "av": "avenue", "bd": "boulevard", "rte": "route"}[
            m[0]
        ],
        voie(s),
    )


def produire(p):
    p.mkdir(parents=True, exist_ok=True)
    t = lire("identites18.csv")
    ids = sorted({x["avis"] for x in t})
    collecter(p / "bo", ids)
    bo = charger(p / "bo", ids)
    for r in t:
        d = bo[r["avis"]]
        if d["empreinte"] != r["avis_sha256"]:
            raise ValueError(r["avis"])
        s = r["siren_propose"]
        nom = r["nom"]
        adr = {(c, v) for k, c, v in adresses(d) if k == nom}
        cp, rue = next(iter(adr)) if len(adr) == 1 else ("", "")
        rue = normal(rue)
        if s:
            url = API + s
            path = p / ("s" + s)
        elif re.fullmatch("[0-9]{5}", cp):
            url = API + quote(nom, safe="") + "&code_postal=" + cp + "&per_page=25"
            path = p / ("u" + empreinte(url.encode())[:16])
        else:
            url = r["annuaire"]
            path = p / ("q" + empreinte(url.encode())[:16])
        a, h = lire_api(path, url)
        matches = set()
        local = set()
        sites = set()
        for z in a.get("results", []):
            sir = z["siren"]
            if (
                not valide(sir)
                or not cle(nom)
                or cle(nom)
                not in [
                    cle(z.get(k))
                    for k in ("nom_raison_sociale", "nom_complet", "sigle")
                ]
            ):
                continue
            if s and s != sir:
                continue
            matches.add(sir)
            for e in [z["siege"]] + (z.get("matching_etablissements") or []):
                key = e.get("siret") or ""
                if (
                    len(key) != 14
                    or not valide(key)
                    or not key.startswith(sir)
                    or not cp
                    or e.get("code_postal") != cp
                ):
                    continue
                if (
                    not e.get("date_creation")
                    or e["date_creation"] > d["dateparution"]
                    or (e.get("date_fermeture") or "9999") < d["dateparution"]
                ):
                    continue
                local.add(sir)
                if (
                    len(rue) >= 8
                    and " " + rue + " " in " " + normal(e.get("adresse")) + " "
                ):
                    sites.add(key)
        candidat = ""
        etat = "sans preuve suffisante"
        if not h:
            etat = "appel indisponible"
        elif s:
            etat = "SIREN et nom recoupés" if matches == {s} else "proposition à revoir"
        elif (
            a["total_results"] <= 25
            and len(local) == 1
            and sites
            and (not r["autres_siren"] or {r["autres_siren"]} == local)
        ):
            candidat = next(iter(local))
            etat = "nouvelle concordance nom, voie et code postal"
        elif len(local) == 1:
            etat = "piste locale"
        yield dict(
            **{
                k: r[k]
                for k in ("avis", "lot", "contrat", "offre", "nom", "siren_propose")
            },
            nouveau=candidat,
            etat=etat,
            sites_concordants=len(sites),
            source=url,
            sha256=h,
        )


if __name__ == "__main__":
    t = list(produire(Path(sys.argv[1])))
    print(Counter(x["etat"] for x in t))
    ecrire("annuaire19.csv", t)
