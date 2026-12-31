"""Reconstituer les CP du tableau 3 et apparier des sites de restauration."""

from pathlib import Path
import csv, re, sys, subprocess, hashlib, itertools
from collections import defaultdict
from scripts.echantillons import ecrire
from scripts.identites17 import valide
from fractions import Fraction

sources = {
    "cour0.pdf": "https://www.ccomptes.fr/system/files/2023-07/20230710-Recours-par-Etat-aux-prestations-intellectuelles-cabinets-conseil_0.pdf",
    "registre": "https://cellar-c2.services.clever-cloud.com/ma-cantine-egalim-prod/media/open_data/registre_cantines.csv?v=202612290101",
    "cant24": "https://cellar-c2.services.clever-cloud.com/ma-cantine-egalim-prod/media/open_data/campagne_td_2024.csv?v=20260222",
}


def paiements(p):
    t = (
        subprocess.check_output(["pdftotext", "-layout", str(p), "-"])
        .decode()
        .split("Somme de CP\n")[1]
        .split("Source :")[0]
    )
    rows = []
    for line in t.strip().splitlines():
        nom, v = re.fullmatch(r"(.+?)  +([\d ]+,\d\d)", line.strip()).groups()
        rows.append(
            dict(
                exercice=2021,
                libelle=nom,
                centimes=int(re.sub(r"\D", "", v)),
                agregat=int(nom.startswith("Union des")),
                source=sources["cour0.pdf"] + "#page=32",
            )
        )
    if len(rows) != 15:
        raise ValueError(t)
    return rows


def paires(d):
    def lire(k):
        with (d / k).open(encoding="utf8", errors="replace") as f:
            yield from csv.DictReader(f)

    def cle(r, p=""):
        return tuple(
            r[p + k]
            for k in [
                "id",
                "siret",
                "department",
                "management_type",
                "production_type",
                "economic_model",
                "sector_list",
            ]
        )

    td = {
        cle(r, "canteen_"): r["id"]
        for r in lire("cant24")
        if r["year"] == "2024" and r["teledeclaration_mode"] == "SITE"
    }
    groupes = defaultdict(list)
    for r in lire("registre"):
        if (
            cle(r) not in td
            or cle(r)[3:] != ("direct", "site", "public", "Secondaire collège")
            or not valide(r["siret"])
            or len(r["siret"]) != 14
        ):
            continue
        q = int(r["yearly_meal_count"] or 0)
        j = int(r["daily_meal_count"] or 0)
        if (
            j
            and 120 * j <= q <= 200 * j
            and r["department"]
            and r["declaration_donnees_2024"] == "True"
        ):
            groupes[r["department"]].append(
                (q, j, r["siret"], r["id"], td[cle(r)], r["name"])
            )
    possibles = []
    for dept, g in groupes.items():
        for a, b in itertools.combinations(sorted(g), 2):
            if (
                a[2][:9] != b[2][:9]
                and abs(b[1] - a[1]) <= 0.05 * min(a[1], b[1])
                and b[0] <= 1.02 * a[0]
            ):
                possibles.append(
                    (Fraction(b[0] - a[0], a[0]), abs(b[1] - a[1]), dept, a, b)
                )
    vus = set()
    for ecart, _, dept, a, b in sorted(possibles):
        if dept in vus:
            continue
        vus.add(dept)
        yield dict(
            departement=dept,
            **{
                k + "_" + side: v
                for side, vals in [("a", a), ("b", b)]
                for k, v in zip(
                    (
                        "repas_an",
                        "repas_jour",
                        "siret",
                        "site",
                        "declaration_2024",
                        "nom",
                    ),
                    vals,
                )
            },
            ecart_pct=round(float(ecart) * 100, 4),
        )
        if len(vus) == 20:
            break


if __name__ == "__main__":
    d = Path(sys.argv[1])
    d.mkdir(parents=True, exist_ok=True)
    rows = []
    for k, u in sources.items():
        if not (d / k).exists():
            subprocess.run(["curl", "-fsSL", u, "-o", str(d / k)], check=True)
        rows.append(
            dict(
                fichier=k,
                url=u,
                sha256=hashlib.sha256((d / k).read_bytes()).hexdigest(),
            )
        )
    ecrire("sources18.csv", rows)
    cp = paiements(d / "cour0.pdf")
    print(sum(x["centimes"] for x in cp))
    ecrire("paiements18.csv", cp)
    p = list(paires(d))
    print(len(p))
    ecrire("paires18.csv", p)
