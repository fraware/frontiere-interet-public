"""Croisement prudent des attributions et de l’annuaire public."""

from scripts.identites17 import valide, liste, valeur
from scripts.registre15 import normaliser, charger, collecter
from scripts.echantillons import lire, ecrire
import hashlib, json, re, sys, time, subprocess
from pathlib import Path
from urllib.parse import quote
from collections import defaultdict, Counter


def cle(x):
    return re.sub(
        r"\b(sas|sasu|sa|sarl|societe anonyme|eurl|sas u)\b", "", normaliser(x or "")
    ).replace(" ", "")


def voie(x):
    return " ".join(
        {
            "av": "avenue",
            "bd": "boulevard",
            "r": "rue",
            "che": "chemin",
            "rte": "route",
            "pl": "place",
            "st": "saint",
        }.get(i, i)
        for i in normaliser(x or "").split()
    )


def adresses(d):
    a = json.loads(d["donnees"])["EFORMS"]["ContractAwardNotice"]
    for z in liste(a["ext:UBLExtensions"]["ext:UBLExtension"]):
        for o in liste(
            z["ext:ExtensionContent"]
            .get("efext:EformsExtension", {})
            .get("efac:Organizations", {})
            .get("efac:Organization")
        ):
            c = o["efac:Company"]
            adr = c.get("cac:PostalAddress", {})
            yield valeur(c.get("cac:PartyName", {}).get("cbc:Name")), valeur(
                adr.get("cbc:PostalZone")
            ), voie(valeur(adr.get("cbc:StreetName")))


def produire(cache, bo):
    cache.mkdir(parents=True, exist_ok=True)
    rows = lire("identites17.csv")
    connus = defaultdict(set)
    for x in rows:
        if x["siren"]:
            connus[cle(x["nom"])].add(x["siren"])
    manquants = [x for x in rows if not x["siren"]]
    ids = sorted({x["avis"] for x in manquants})
    collecter(bo, ids)
    docs = charger(bo, ids)
    for x in manquants:
        n = x["nom"]
        d = docs[x["avis"]]
        adr = {(p, v) for a, p, v in adresses(d) if a == n}
        url = (
            "https://recherche-entreprises.api.gouv.fr/search?q="
            + quote(n, safe="")
            + "&per_page=25"
        )
        f = cache / ("n" + hashlib.sha256(n.encode()).hexdigest()[:16])
        if not f.exists():
            time.sleep(0.25)
            subprocess.run(["curl", "-fsSL", url, "-o", str(f)], check=True)
        res = json.loads(f.read_bytes())
        match = set()
        local = set()
        exact = set()
        for a in res["results"]:
            s = a["siren"]
            if (
                not valide(s)
                or not cle(n)
                or cle(n)
                not in [
                    cle(a.get(k))
                    for k in ("nom_complet", "nom_raison_sociale", "sigle")
                ]
            ):
                continue
            match.add(s)
            for e in [a["siege"]] + (a.get("matching_etablissements") or []):
                t = e.get("siret") or ""
                if (
                    len(t) != 14
                    or not valide(t)
                    or t[:9] != s
                    or not e.get("date_creation")
                    or e["date_creation"] > d["dateparution"]
                    or (e.get("date_fermeture") or "9999") < d["dateparution"]
                ):
                    continue
                for p, v in adr:
                    if not p or e.get("code_postal") != p:
                        continue
                    local.add(s)
                    rue = voie(
                        " ".join(
                            e.get(k) or ""
                            for k in (
                                "numero_voie",
                                "indice_repetition",
                                "type_voie",
                                "libelle_voie",
                            )
                        )
                    )
                    if len(v) >= 6 and (
                        rue == v or voie(e.get("adresse")).startswith(v + " ")
                    ):
                        exact.add(s)
        appui = connus[cle(n)]
        etat = "sans correspondance"
        if match:
            etat = "nom seul ou ambigu"
        if len(local) == 1:
            etat = "piste postale"
        if (
            len(adr) == 1
            and len(local) == 1
            and res["total_results"] <= 25
            and (not appui or appui == local)
        ):
            if exact == local:
                etat = "nom et voie concordants"
            elif appui == local:
                etat = "nom, code postal et autre attribution"
        ok = etat.startswith("nom et") or etat.startswith("nom,")
        yield dict(
            **{k: x[k] for k in ("avis", "lot", "contrat", "offre", "nom")},
            siren_propose=next(iter(local)) if ok else "",
            etat=etat,
            unites_meme_nom=len(match),
            unites_locales=len(local),
            autres_siren=" ".join(sorted(appui)),
            avis_sha256=d["empreinte"],
            reponse_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
            annuaire=url,
        )


if __name__ == "__main__":
    t = list(produire(*map(Path, sys.argv[1:])))
    print(Counter(x["etat"] for x in t))
    ecrire("identites18.csv", t)
