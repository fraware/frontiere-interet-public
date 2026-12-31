"""Reconstituer les fins de contrats et éprouver les moyennes publiées."""

from scripts.echantillons import lire, ecrire
from pathlib import Path
import sys, hashlib, zipfile, xml.etree.ElementTree as ET
from decimal import Decimal as D
from collections import Counter

URL = "https://donneesquebec.ca/recherche/dataset/d23b2e02-085d-43e5-9e6e-e1d558ebfdd5/resource/d892843d-f809-4e7e-9304-409aa33365bf/download/avril-2024.zip"


def contrats(p, *, inclure_sous_dossiers=True):
    for source in lire("quebec21.csv"):
        archive = p.parent / source["fichier"]
        if hashlib.sha256(archive.read_bytes()).hexdigest() != source["sha256"]:
            raise ValueError(archive)
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if h != "57efa3bc4d28b04c6897c6634f7ca447a6774c9046c94367e3fa5b1282b6374b":
        raise ValueError(URL)
    with zipfile.ZipFile(p) as z:

        def lire_xml(k):
            return ET.fromstring(z.read(k + "_20240401_20240430.xml"))

        def cle(a):
            return a.findtext("numeroseao"), a.findtext("numero")

        rejets = {
            cle(x)
            for k in ("AvisRevisions", "ContratsRevisions", "DepensesRevisions")
            for x in lire_xml(k)
        }
        a = list(lire_xml("Avis"))
        c = lire_xml("Contrats")
        provenances = {cle(x): p.name for x in a}
        for path in [
            p.parent / r["fichier"]
            for r in lire("quebec21.csv")
            if r["fichier"] != p.name
        ]:
            with zipfile.ZipFile(path) as old:
                for nom in old.namelist():
                    fichier = Path(nom).name if inclure_sous_dossiers else nom
                    if fichier.startswith("Avis_"):
                        for x in ET.fromstring(old.read(nom)):
                            a.append(x)
                            provenances[cle(x)] = path.name
                    if fichier.startswith(
                        ("AvisRevisions_", "ContratsRevisions_", "DepensesRevisions_")
                    ):
                        rejets.update(map(cle, ET.fromstring(old.read(nom))))
        uniques = Counter(map(cle, a))
        fins = Counter(map(cle, c))
        idx = {cle(x): x for x in a}
        for x in sorted(c, key=cle):
            k = cle(x)
            if uniques[k] != 1 or fins[k] != 1 or k in rejets:
                continue
            v = idx[k]
            fs = [
                f
                for f in v.findall("fournisseurs/fournisseur")
                if f.findtext("adjudicataire") == "1"
            ]
            if len(fs) != 1:
                continue
            f = fs[0]
            neq = f.findtext("neq")
            if (
                not neq
                or neq != x.findtext("neqcontractant")
                or f.findtext("nomorganisation") != x.findtext("nomcontractant")
            ):
                continue
            debut = v.findtext("dateadjudication")
            fin = x.findtext("datefinale")
            if (
                not debut
                or not fin
                or not debut <= fin <= x.findtext("datepublicationfinale")
            ):
                continue
            initial = D(f.findtext("montantcontrat") or "0")
            total = D(f.findtext("montanttotalcontrat") or "0")
            final = D(x.findtext("montantfinal") or "0")
            if initial <= 0 or final <= 0:
                continue
            yield dict(
                seao=k[0],
                reference=k[1],
                organisme=v.findtext("organisme"),
                objet=" ".join(v.findtext("titre").split()),
                titulaire=f.findtext("nomorganisation"),
                neq=neq,
                adjudication=debut,
                fin=fin,
                publication=x.findtext("datepublicationfinale"),
                initial_cad=initial,
                final_cad=final,
                ecart_cad=final - initial,
                archive=provenances[k],
                total_avis_cad=total,
                avis=v.findtext("hyperlienseao"),
            )


def repas():
    for x in lire("repas20.csv"):
        if not int(x["ecart_centimes"]):
            continue
        a = int(x["achats_ttc_centimes"])
        n = int(x["repas"])
        p = int(x["denrees_publie_centimes"])
        # Dénominateurs entiers compatibles avec un arrondi au centime le plus proche.
        yield dict(
            etablissement=x["etablissement"],
            repas=n,
            achats_centimes=a,
            publie_centimes=p,
            quotient_centimes=x["denrees_calcule_centimes"],
            borne_min=2 * a // (2 * p + 1) + 1,
            borne_max=2 * a // (2 * p - 1),
            ecart_au_produit_centimes=a - p * n,
            source=x["source"],
        )


if __name__ == "__main__":
    # Reproduire strictement la sélection historique du cycle 21.
    t = list(contrats(Path(sys.argv[1]), inclure_sous_dossiers=False))
    print("éligibles", len(t))
    u = [
        r
        for r in t
        if r["adjudication"][:4] == r["fin"][:4] and r["fin"].startswith("2024")
    ]
    print(len(u))
    ecrire("clotures21.csv", u[:10])
    ecrire("ecarts21.csv", list(repas()))
