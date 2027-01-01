"""Croiser les avis DILA, listes annuelles de Bourg et données de notification."""

import json, re, html, hashlib, subprocess, sys
from pathlib import Path
from scripts.collecte12 import appel
from scripts.echantillons import lire, ecrire

BASE = "https://www.bourgenbresse.fr"
REG = {
    2006: (14, "06/129", "CODEP", 50000),
    2007: (22, "07/174", "CGE DISTRIBUTION", 75000),
    2008: (19, "08/183", "CODEP", 90000),
    2009: (10, "09/194", "CLE", 80000),
    2011: (11, "11/023", "COMPTOIR LYONNAIS D'ELECTRICITE", 160000),
    2013: (12, "13/011", "CODEP ELECTRICITE", 160000),
    2015: (8, "14/124", "SONEPAR SUD-EST", 200000),
    2016: (11, "16/149", "SONEPAR", 100000),
}


def telecharger(url, f):
    if not f.exists():
        subprocess.run(
            ["curl", "-fsSL", "--max-time", "90", url, "-o", str(f)], check=True
        )
    return f.read_bytes()


def listes(d):
    page = telecharger(BASE + "/205-marches-publics.htm", d / "bpage30").decode()
    urls = re.findall(
        'href="(/cms_viewFile.php[^"]*Marches-conclus-en-[0-9]{4}.pdf)"', page, re.I
    )
    if len(set(urls)) != 12:
        raise ValueError("liste modifiée")
    for u in sorted(urls, key=lambda s: s[-8:]):
        an = int(u[-8:-4])
        lien = BASE + html.unescape(u)
        p = d / f"reg{an}.pdf"
        b = telecharger(lien, p)
        pages = (
            subprocess.check_output(["pdftotext", "-layout", str(p), "-"])
            .decode()
            .split("\f")
        )
        pos = [
            i + 1
            for i, s in enumerate(pages)
            if re.search("fourniture de lampes", s, re.I)
        ]
        page, ref, nom, montant = REG.get(an, ("", "", "", ""))
        if pos != ([page] if page else []):
            raise ValueError(an)
        if page:
            s = " ".join(pages[page - 1].split())
            if (
                ref not in s
                or any(m not in s for m in nom.split())
                or f"{montant:,}".replace(",", " ") not in s
            ):
                raise ValueError((an, ref, nom))
        yield dict(
            annee=an,
            page=page,
            numero=ref,
            denomination=nom,
            montant_affiche=montant,
            sha256=hashlib.sha256(b).hexdigest(),
            lien=lien,
        )


def avis(d):
    for lieu, objet, mot, acheteur in [
        ("bourg", "lampes", "bourg", "Ville de Bourg-en-Bresse"),
        ("saint", "curage", "raphael", "Commune de Saint-Raphaël"),
    ]:
        p = d / (lieu + "30.json")
        if not p.exists():
            x = appel(
                dict(
                    where=f"search(objet,'{objet}') AND search(nomacheteur,'{mot}')",
                    limit=100,
                    order_by="dateparution DESC",
                )
            )
            p.write_text(json.dumps(x, ensure_ascii=False))
        data = json.loads(p.read_bytes())
        if len(data["results"]) != data["total_count"]:
            raise ValueError("pagination")
        for x in data["results"]:
            if x["nomacheteur"] != acheteur or x["dateparution"] > "2027-01-01":
                continue
            k = x["idweb"]
            s = x["donnees"].replace("\xa0", " ")
            if k == "22-167944" and not all(
                v in s
                for v in [
                    "16/12/22",
                    "Sud Est Assainissement Du Var",
                    "23 660,00",
                    "35 000",
                ]
            ):
                raise ValueError(k)
            if k == "20-12983" and not all(
                v in s for v in ["2020-01-23", "SEAV", "28350"]
            ):
                raise ValueError(k)
            h = hashlib.sha256(
                json.dumps(x, ensure_ascii=False, sort_keys=True).encode()
            ).hexdigest()
            yield dict(
                avis=k,
                acheteur=acheteur,
                publication=x["dateparution"],
                nature=x["nature"],
                objet=x["objet"],
                montant_attribution={"22-167944": 23660, "20-12983": 28350}.get(k, ""),
                sha256=h,
                source="https://www.boamp.fr/pages/avis/?q=idweb:" + k,
            )


if __name__ == "__main__":
    d = Path(sys.argv[1])
    d.mkdir(exist_ok=True, parents=True)
    ecrire("listes30.csv", list(listes(d)))
    ecrire("avis30.csv", list(avis(d)))
