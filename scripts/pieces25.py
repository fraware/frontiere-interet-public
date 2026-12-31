"""Contrôler les annexes par page. Aucune conversion d'engagement en paiement."""

from pathlib import Path
from decimal import Decimal as D, ROUND_HALF_UP
from scripts.echantillons import lire, ecrire
import sys, subprocess, re, hashlib

MIFI = "https://cdn-contenu.quebec.ca/cdn-contenu/adm/min/immigration/publications-adm/acces-information/engagements-financiers/2024/Engagements_financiers_2024-"
HASH = [
    "65f778c0f13cb0408664b4fed9995bd979979bee6fb885aec3301d7ddb49f225",
    "7cecaa8b8d9e6321dcc83e48c41208b5d74ad8646dc80675e6171ebe2e5cdbb4",
    "ace22102c9614a82006a69156c658ec02cd389908d280f39b936ec214e2d82cd",
    "9649db48dac8f7085816c5fb629ba2c7e28258ac983e997e643a41e97666611e",
    "3df7528299524107ec54cddbbe5c7ec502f327ca2e2fd7bd180a46bda92445a5",
]


def pages(p, url, h):
    f = p / (h + ".pdf")
    if not f.exists():
        subprocess.run(["curl", "-fsSL", "--retry", "2", url, "-o", str(f)], check=True)
    if hashlib.sha256(f.read_bytes()).hexdigest() != h:
        raise ValueError(url)
    return (
        subprocess.check_output(["pdftotext", "-layout", str(f), "-"])
        .decode()
        .split("\f")
    )


def engagements(p):
    for i, h in enumerate(HASH, 2):
        url = MIFI + f"{i:02}.pdf"
        for j, page in enumerate(pages(p, url, h), 1):
            for x in lire("soldes24.csv"):
                if not x["reference"].startswith("55307"):
                    continue
                for ligne in page.splitlines():
                    if x["reference"] not in ligne:
                        continue
                    a = re.findall(r"([0-9][0-9 ]*(?:,\d{2})?)\s*\$", ligne)
                    if len(a) != 2 or a[0].strip() != a[1].strip():
                        raise ValueError(ligne)
                    v = D(a[0].replace(" ", "").replace(",", "."))
                    z = next(
                        (
                            k
                            for k in ("initial", "final")
                            if D(x[k]).quantize(
                                D(".01") if "," in a[0] else D("1"),
                                rounding=ROUND_HALF_UP,
                            )
                            == v
                        ),
                        "divergent",
                    )
                    yield dict(
                        reference=x["reference"],
                        mois=i,
                        page=j,
                        montant_cad=v,
                        rapprochement=z,
                        source=url,
                        sha256=h,
                    )


def finances(t):
    for r in lire("soldes24.csv"):
        v = [x for x in t if x["reference"] == r["reference"]]
        yield dict(
            seao=r["seao"],
            reference=r["reference"],
            montant_final=r["final"],
            mentions_mifi=len(v) if r["reference"].startswith("55307") else "",
            autre_document=r["complement"],
            paiement="",
            statut=(
                "engagement documenté"
                if v
                else (
                    "voir pièce antérieure"
                    if r["complement"]
                    else "aucune nouvelle pièce probante"
                )
            ),
        )


def entrees(p):
    url = "https://www.interieur.gouv.fr/sites/minint/files/medias/documents/2025-09/rapport-social-unique-2022.pdf"
    h = "ac97b8e0d919c8e8034917abc80b719ef37b9e380bc08edf011c20b089bf4c22"
    s = pages(p, url, h)
    a = " ".join(s[47].split())
    b = " ".join(s[49].split())
    if (
        "Technicien SIC 13 111 124" not in a
        or "Recrutement par concours 7 49 56 Technicien SIC Recrutement sans concours - 5 5"
        not in b
    ):
        raise ValueError(url)
    yield dict(
        annee=2022,
        entrees=57 + 1 + 56 + 5 + 1 + 4,
        concours=7 + 49,
        session="",
        desistements="",
        source=url,
        pages="48 50",
        sha256=h,
    )
    t = lire("entrees24.csv")
    yield dict(
        annee=2023,
        entrees=sum(int(x["total"]) for x in t),
        concours=sum(int(x["concours"]) for x in t),
        session="",
        desistements="",
        source=t[0]["source"],
        pages="48 51 54 57",
        sha256=lire("pieces24.csv")[-1]["sha256"],
    )


def repas():
    """Enveloppes de sensibilité, hors incertitudes non quantifiées sur les estimations."""
    for x, y in zip(lire("charges24.csv"), lire("repas20.csv"), strict=True):
        if (
            x["site"] != y["etablissement"]
            or x["denrees_ttc_centimes"] != y["achats_ttc_centimes"]
        ):
            raise ValueError(x)
        n, m = int(x["repas_min"]), int(x["repas_max"])
        c = D(y["achats_ttc_centimes"]) / 100
        bas = haut = mini = maxi = ""
        if y["cout_estime_eur"]:
            v = D(y["cout_estime_eur"].replace(",", "."))
            haut = D("9.60") if "Vauban" in x["site"] else v
            bas = v
            mini, maxi = bas * n, haut * m
        yield dict(
            site=x["site"],
            repas_min=n,
            repas_max=m,
            denrees_par_repas_min=round(c / m, 4),
            denrees_par_repas_max=round(c / n, 4),
            cout_estime_min=bas,
            cout_estime_max=haut,
            enveloppe_min=mini,
            enveloppe_max=maxi,
            execute="",
            source=y["source"],
        )


if __name__ == "__main__":
    p = Path(sys.argv[1])
    p.mkdir(parents=True, exist_ok=True)
    t = list(engagements(p))
    ecrire("engagements25.csv", t)
    ecrire("reglements25.csv", list(finances(t)))
    ecrire("repas25.csv", list(repas()))
    ecrire("entrees25.csv", list(entrees(p)))
