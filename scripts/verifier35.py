"""Rejeu local des contrôles sur pièces extraites, sans appel réseau."""

import json, sys, hashlib, tarfile, subprocess, tempfile
from pathlib import Path
from scripts.echantillons import lire
from scripts.familles34 import NOMS
from scripts.finances35 import montants, sorties
from scripts.mesures35 import instruction
from scripts.points35 import apparier


def verifier(d):
    for r in lire("pieces35.csv"):
        p = d / r["piece"]
        if hashlib.sha256(p.read_bytes()).hexdigest() != r["sha256"]:
            raise ValueError(p)
    for p in d.glob("*.json"):
        for nom, v in json.loads(p.read_bytes()).items():
            if hashlib.sha256((d / nom).read_bytes()).hexdigest() != v["sha256"]:
                raise ValueError(nom)
    for r in lire("justice33.csv"):
        if (
            hashlib.sha256(
                (d / "justice" / r["membre"].replace("/", "_")).read_bytes()
            ).hexdigest()
            != r["sha256"]
        ):
            raise ValueError(r["membre"])

    def fiches(n):
        return json.loads((d / "finance" / (n + ".json")).read_bytes())["results"]

    for n, ident, date in [
        ("824484653", "A202200812663", "2022-04-26"),
        ("956500367", "B202201312973", "2022-07-07"),
    ]:
        (x,) = [r for r in fiches("bodacc" + n) if r["id"] == ident]
        if x["dateparution"] != date:
            raise ValueError(ident)
    for n, s in [
        ("956500367", "95650036700670"),
        ("Sonepar_France_Distribution_112_Jean_Jaures_Lyon", "82448465304253"),
    ]:
        x = fiches(n)[0]
        if x["siren"] != s[:9] or s not in {
            y["siret"]
            for y in [x["siege"], *x["matching_etablissements"]]
            if y["adresse"].startswith("112 AV")
            and "JEAN JAURES 69007 LYON" in y["adresse"]
        }:
            raise ValueError(s)
    for nom, f in [
        ("belib", apparier),
        ("examens", sorties),
        ("montants", montants),
        ("instruction", instruction),
    ]:
        if lire(nom + "35.csv") != [{k: str(v) for k, v in x.items()} for x in f(d)]:
            raise ValueError(nom)
    with tempfile.TemporaryDirectory() as t:
        for n in NOMS:
            with tarfile.open(d / "paquets" / (n + ".tgz")) as a:
                a.extractall(Path(t) / n, filter="data")
        x = json.loads(
            subprocess.check_output(["node", "scripts/compatibilite35.cjs", t])
        )
        if lire("interfaces35.csv") != [
            dict(
                nom=r["nom"],
                anciens=str(r["essais"]),
                nouveaux=str(r.get("supplement", 0)),
                divergences=str(r["divergences"]),
            )
            for r in x
        ]:
            raise ValueError("interfaces")
    print("Contrôles sur pièces conformes")


if __name__ == "__main__":
    verifier(Path(sys.argv[1]))
