"""Contrôles des dates et montants. Les scénarios ne valent pas attribution."""

from pathlib import Path
import json, re, html, sys
from itertools import product
from collections import Counter
from decimal import Decimal as D, ROUND_HALF_UP
from xml.etree import ElementTree as ET
from scripts.echantillons import lire, ecrire
from scripts.finances35 import lecture


def lignes(d):
    def ligne(i):
        return json.loads((d / f"rang{i}.json").read_text())["ligne"]

    def modifications(i):
        return [r["modification"] for r in ligne(i)["modifications"]]

    m = modifications(130088)
    if m != modifications(366176) or m[:3] != modifications(23114):
        raise ValueError("versions")
    montant = D(ligne(130088)["montant"])
    yield dict(
        numero=0, date="2022-04-26", euros=montant, variation="", dernier_repere=""
    )
    repere = 0
    for x in m:
        v = x.get("montant")
        yield dict(
            numero=x["id"],
            date=x["dateNotificationModification"],
            euros=v or "",
            variation=D(v) - montant if v else "",
            dernier_repere=repere if v else "",
        )
        if v:
            montant, repere = D(v), x["id"]


def conflits(d):
    t = ET.parse(d / "ted302920-2020.xml")
    (lot,) = [
        r
        for r in t.iter()
        if r.tag.endswith("}AWARD_CONTRACT") and r.findtext("{*}LOT_NO") == "3"
    ]
    if (
        lot.find(".//{*}NO_AWARDED_TO_GROUP") is None
        or lot.findtext(".//{*}OFFICIALNAME") != "Guintoli"
        or lot.findtext(".//{*}DATE_CONCLUSION_CONTRACT") != "2020-02-24"
    ):
        raise ValueError("lot")
    valeur = D(lot.findtext(".//{*}VAL_TOTAL"))
    (b,) = [
        x
        for x in json.load(open(d / "boamp0.json"))["results"]
        if x["idweb"] == "20-82156"
    ]
    if "Guintoli" not in b["titulaire"] or str(valeur) not in str(b):
        raise ValueError("BOAMP")
    for i in (288434, 451197):
        r = json.load(open(d / f"rang{i}.json"))["ligne"]
        if D(str(r["montant"])) != valeur or str(r["id"]) != "2020012300":
            raise ValueError(i)
    for i in (2506668, 2506670):
        s = lecture(d / f"DTA_{i}_20260220.xml")
        if not all(q in s for q in ["560 395,40", "29 mai 2020", "VRD 78", "Guintoli"]):
            raise ValueError(i)
    s = re.sub(r",\s+", ",", lecture(next(d.glob("TA75*2514863*.xml"))))
    for q in ("1 459,24", "1 158,38", "103,83", "171,28"):
        if q not in s:
            raise ValueError(q)
    for n, a, b in [
        ("Châteaudun, prix publié et montant allégué", int(100 * valeur), 56039540),
        (
            "Châteaudun, indemnité sur prix publié à 5 % et demande",
            int(5 * valeur),
            2801977,
        ),
        ("Paris, ventilation du mandat", 145924, 115838 + 10383 + 17128),
        ("Paris, plafond et déclaration", 15565071, 15165471),
    ]:
        yield dict(controle=n, a_centimes=a, b_centimes=b, ecart_centimes=a - b)


def concentration(d):
    ann = json.load(open(d / "adresse2.json"))["results"]
    for siren, siret in [
        ("758200257", "75820025700106"),
        ("494800196", "49480019600037"),
    ]:
        (x,) = [r for r in ann if r["siren"] == siren]
        (e,) = [y for y in x["matching_etablissements"] if y["siret"] == siret]
        if (
            "17 AV ARSENE D ARSONVAL" not in e["adresse"]
            or not e["date_creation"] < "2013-02-13" < e["date_fermeture"]
        ):
            raise ValueError(siren)
    brut = [x["titulaire"] for x in lire("lampes33.csv") + lire("attributions31.csv")]

    def resultat(h, t):
        c = Counter(t)
        return dict(
            hypothese=h,
            attributions=len(t),
            classes=len(c),
            premier=max(c.values()),
            somme_carres=sum(n * n for n in c.values()),
            denominateur=len(t) ** 2,
            hhi_10000=round(10000 * sum(n * n for n in c.values()) / len(t) ** 2, 2),
        )

    yield resultat("libellés exacts", brut)
    for a, b in product(["758200257", "494800196"], ["824484653", "non résolu 2022"]):
        t = [
            "758200257",
            "308403955",
            a,
            "956500367",
            "956500367",
            "494800196",
            "956500367",
            "956500367",
            "956500367",
            b,
            "824484653",
        ]
        yield resultat(f"SIREN candidats, 2008 {a}, 2022 {b}", t)
        if b == "824484653" and a == "758200257":
            yield resultat(
                "regroupement rétrospectif des trois projets de fusion",
                ["CODEP" if i in ("758200257", "494800196") else "SONEPAR" for i in t],
            )


def couts(d):
    def texte(p):
        return " ".join(
            html.unescape(re.sub("<[^>]*>", " ", (d / p).read_text())).split()
        )

    s = texte("visas.html")
    if (
        "Contrôle approfondi des pièces jointes 5 90 65 30,88" not in s
        or "49,7" not in s
        or "3 736 euros par mois" not in texte("insee.html")
    ):
        raise ValueError("référence")
    for h in (1200, 1400, 1600):
        for nom, m in [
            ("minimum conditionnel", 5),
            ("milieu conditionnel", D("47.5")),
            ("maximum conditionnel", 90),
            ("moyenne pondérée de la rubrique", D("47.5") * D("0.65")),
            ("dossier entier publié", D("49.7")),
        ]:
            yield dict(
                reference=nom,
                minutes=m,
                heures_imputables=h,
                salaire_brut_mensuel=3736,
                euros_bruts=(D(3736) * 12 * m / (60 * h)).quantize(
                    D("0.01"), rounding=ROUND_HALF_UP
                ),
            )


if __name__ == "__main__":
    d = Path(sys.argv[1]) / "finance"
    for k, f in [
        ("touraine", lignes),
        ("ecarts", conflits),
        ("concentration", concentration),
        ("instruction", couts),
    ]:
        ecrire(k + "36.csv", list(f(d)))
