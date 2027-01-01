"""Relecture des listes municipales et sensibilité à un coût d'analyse inconnu."""

from pathlib import Path
import hashlib, subprocess, sys
from fractions import Fraction
from scripts.echantillons import lire, ecrire
from scripts.veille32 import choix


def pages(d):
    for a in lire("municipalite33.csv"):
        p = d / (a["annee"] + ".pdf")
        if hashlib.sha256(p.read_bytes()).hexdigest() != a["sha256"]:
            raise ValueError(p)
        texte = subprocess.check_output(["pdftotext", "-layout", p, "-"]).decode()
        for x in lire("lampes33.csv"):
            if x["annee"] != a["annee"]:
                continue
            page = " ".join(texte.split("\f")[int(x["page"]) - 1].split())
            ref = x["reference"]
            k = page.index(ref)
            zone = page[max(0, k - 210) : k + 110]
            if not all(
                c in zone
                for c in [
                    x["titulaire"],
                    x["libelle"],
                    format(int(x["montant_affiche"]), ",").replace(",", " "),
                ]
            ):
                raise ValueError((p, ref))
            yield x


def budgets():
    # Valeur brute par retour fixée au scénario central du cycle précédent.
    for lieu, procedure, cout in [
        ("Mulhouse", "MAPA", 3476),
        ("Ardenne Métropole", "MAPA", 6750),
        ("Mulhouse", "formalisée", 11100),
        ("Mulhouse", "formalisée restreinte", 12385),
    ]:
        for part in (1, 2, 5):
            seuil = Fraction(cout * part, 100)
            t = []
            for x in lire("rares27.csv"):
                action = choix(
                    *(
                        int(x[k])
                        for k in ("n", "positifs", "n_groupe", "positifs_groupe")
                    ),
                    seuil,
                    5000,
                )[0]
                t.append((action, int(x["y"])))
            n = sum(a == "instruire" for a, _ in t)
            y = sum(v for a, v in t if a == "instruire")
            yield dict(
                collectivite=lieu,
                procedure=procedure,
                cout_complet_euros=cout,
                part_pct=part,
                cout_signal_centimes=cout * part,
                instructions=n,
                abstentions=sum(a == "abstention" for a, _ in t),
                retours=y,
                net_centimes=y * 500000 - n * cout * part,
            )


if __name__ == "__main__":
    d = Path(sys.argv[1])
    if len(list(pages(d))) != 8:
        raise ValueError("listes")
    p = d / "rav33.pdf"
    if (
        hashlib.sha256(p.read_bytes()).hexdigest()
        != "e8fc830077045029754e0e87ac356c115b2f08bd8565fbd5ddeb382dbe19fc74"
    ):
        raise ValueError(p)
    page = " ".join(
        subprocess.check_output(
            ["pdftotext", "-layout", "-f", "90", "-l", "90", p, "-"]
        )
        .decode()
        .split()
    )
    if not all(
        x in page
        for x in (
            "Ardenne Métropole",
            "Mulhouse",
            "3 476 €",
            "6 750 €",
            "11 100 €",
            "12 385 €",
        )
    ):
        raise ValueError("coûts")
    ecrire("budgets33.csv", list(budgets()))
