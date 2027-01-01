"""Chronique municipale et scénarios en salaire brut, hors charges patronales."""

from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import re, html, hashlib, sys
from scripts.echantillons import lire, ecrire


def calendrier(d):
    ref = {}
    for x in lire("municipalite33.csv") + lire("attributions31.csv"):
        an = x.get("annee") or x["notification"][:4]
        p = d / (an + ".pdf")
        if p.exists() and hashlib.sha256(p.read_bytes()).hexdigest() != x["sha256"]:
            raise ValueError(p)
        ref[an] = "PDF vérifié" if p.exists() else "extrait antérieur"
    obs = {x["annee"]: x for x in lire("lampes33.csv")}
    obs.update({x["notification"][:4]: x for x in lire("attributions31.csv")})
    dernier = ""
    for i in range(2005, 2027):
        a = str(i)
        x = obs.get(a, {})
        n = x.get("titulaire", "")
        famille = (
            "SONEPAR"
            if n.startswith("SONEPAR")
            else "CODEP" if n.startswith("CODEP") else n
        )
        etat = "inconnu"
        if famille:
            etat = (
                "première observation"
                if not dernier
                else "même enseigne" if famille == dernier else "libellé différent"
            )
            dernier = famille
        yield dict(
            annee=a,
            reference=x.get("reference", ""),
            titulaire=n,
            comparaison_au_precedent_observe=etat,
            document=ref.get(
                a, "consultation 18-177774" if a == "2019" else "aucune preuve retenue"
            ),
            page=x.get("page", x.get("page_pdf", "")),
        )


def texte(p):
    return " ".join(html.unescape(re.sub("<[^>]*>", " ", p.read_text())).split())


def cout(d):
    ue = texte(d / "ue.html")
    if "Fonctionnaires" not in texte(
        d / "salaires.html"
    ) or "2 926 1,2 2 383 1,4" not in texte(d / "salaires.html"):
        raise ValueError("Insee")
    j = ue.split("Table 94: Median person days spent per public procurement procedure")[
        -1
    ].split("Table 95:")[0]
    c = ue.split("Table 96: Cost per above EU thresholds public procurement procedure")[
        -1
    ].split("Table 97:")[0]
    for en, fr in [
        ("Open", "ouverte"),
        ("Restricted", "restreinte"),
        ("Negotiated", "négociée"),
        ("Framework contracts - all calls", "accord-cadre"),
        ("Overall", "ensemble"),
    ]:
        jours = int(j.split(en + " ")[1].split()[3])
        montant = int(c.split(en + " ")[1].split()[4].replace(",", ""))
        for an in [200, 220, 230]:

            def brut(n):
                return (Decimal(2926 * 12) * n / an).quantize(
                    Decimal(".01"), rounding=ROUND_HALF_UP
                )

            yield dict(
                procedure=fr,
                jours_agent_UE=jours,
                cout_UE_euros=montant,
                jours_annuels_hypothese=an,
                brut_mensuel_FPT=2926,
                brut_procedure_euros=brut(jours),
                brut_alerte_30_min_sur_7h=brut(Decimal(1) / 14),
            )


if __name__ == "__main__":
    d = Path(sys.argv[1])
    ecrire("activites34.csv", list(cout(d)))
    ecrire("enseignes34.csv", list(calendrier(d)))
