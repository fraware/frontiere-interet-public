"""Contrôle du SIRET déclaré et de sa relation à l'unité légale dans l'annuaire."""

import json, sys, subprocess, hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from scripts.echantillons import lire, ecrire


def valide(k):
    if not k.isascii() or not k.isdigit() or len(k) != 14:
        return False
    return (
        sum(
            sum(map(int, str(int(c) * (2 if i % 2 == 0 else 1))))
            for i, c in enumerate(k)
        )
        % 10
        == 0
    )


def chercher(p):
    p.mkdir(exist_ok=True, parents=True)
    data = {
        i: v
        for i, v in map(json.loads, (p.parent / "titulaires").read_text().splitlines())
    }

    def telecharger(k):
        f = p / k
        if not f.exists():
            r = subprocess.run(
                [
                    "curl",
                    "-fsSL",
                    "--max-time",
                    "40",
                    "--retry",
                    "1",
                    "https://recherche-entreprises.api.gouv.fr/search?q="
                    + k
                    + "&per_page=1",
                ],
                capture_output=True,
            )
            if r.returncode == 0 and "results" in json.loads(r.stdout):
                f.write_bytes(r.stdout)

    with ThreadPoolExecutor(3) as pool:
        list(
            pool.map(
                telecharger,
                sorted(
                    {
                        str(x["id"])
                        for v in data.values()
                        for x in v
                        if valide(str(x.get("id", "")))
                    }
                ),
            )
        )
    telecharger("562077503")
    for r in lire("notifications25.csv"):
        for x in data[int(r["rang"])]:
            k = str(x.get("id", ""))
            b = (p / k).read_bytes() if valide(k) and (p / k).exists() else b""
            if k == "56207750356207":
                b = (p / k[:9]).read_bytes()
            a = json.loads(b)["results"] if b else []
            u = next((v for v in a if v["siren"] == k[:9]), {})
            if not valide(k) and u.get("nom_complet") != r["titulaire"]:
                u = {}
            e = next(
                (
                    z
                    for z in [u.get("siege") or {}]
                    + (u.get("matching_etablissements") or [])
                    if z.get("siret") == k
                ),
                {},
            )
            yield dict(
                rang=r["rang"],
                origine=r["origine"],
                type_id=x.get("typeIdentifiant"),
                siret=k if k.isdigit() and len(k) == 14 else "",
                siret_valide=int(valide(k)),
                siren_confirme=u.get("siren", ""),
                etablissement_confirme=int(bool(e)),
                etat=e.get("etat_administratif", ""),
                nom_unite=(
                    u.get("nom_complet", "")
                    if u.get("nature_juridique") != "1000"
                    else ""
                ),
                empreinte=hashlib.sha256(b).hexdigest() if b else "",
            )


if __name__ == "__main__":
    ecrire("titulaires26.csv", list(chercher(Path(sys.argv[1]) / "annuaire")))
