"""Relecture ciblée. Les associations sémantiques du codage restent manuelles."""

from pathlib import Path
import re, sys, hashlib
from xml.etree import ElementTree as ET
from datetime import date
from scripts.echantillons import lire, ecrire


def normaliser(s):
    return " ".join(s.casefold().replace("’", "'").split())


def verifier(x, b):
    root = ET.fromstring(b)
    if (
        root.findtext("Dossier/Numero_Dossier") != x["dossier"]
        or root.findtext("Dossier/Code_Juridiction") != x["tribunal"]
    ):
        raise ValueError("identité")
    jour = root.findtext("Dossier/Date_Lecture")
    texte = normaliser(" ".join(root.itertext()))
    for k in ("entreprise", "acheteur"):
        if normaliser(x[k]) not in texte:
            raise ValueError(x["dossier"] + " " + k)
    p = x["point"]
    # Préserver les sauts de paragraphes XML pour ne pas couper « VRD 78. ».
    brut = re.sub(r"<br\s*/?>|</p>", "\n", b.decode("utf-8-sig"))
    lignes = re.sub("<[^>]+>", "", brut).splitlines()
    phrases = [normaliser(v) for v in lignes if v.strip().startswith(p + ". ")]
    a, c = x["montant"].split(",")
    prix = (
        r"(?<!\d)"
        + r"[ .]?".join(
            [a[: (len(a) - 1) % 3 + 1]] + re.findall("...", a[(len(a) - 1) % 3 + 1 :])
        )
        + (r"(?:, ?00)?" if c == "00" else ", ?" + c)
        + r" (?:euros|€)"
    )
    if not any(
        re.search(prix, s) and re.search("payé|versé|réglé|paiement", s)
        for s in phrases
    ):
        raise ValueError(x["dossier"] + " prix")
    if x["date_paiement"]:
        d = date.fromisoformat(x["date_paiement"])
        mois = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()[
            d.month - 1
        ]
        if not any(f"{d.day} {mois} {d.year}" in s for s in phrases):
            raise ValueError(x["dossier"] + " jour")
    return dict(
        **x,
        centimes=int(a + c),
        lecture=jour,
        source=f"https://opendata.justice-administrative.fr/DTA/{jour[:4]}/{jour[5:7]}/TA_{jour[:4]}{jour[5:7]}.zip",
        membre=x["tribunal"]
        + "/DTA_"
        + x["dossier"]
        + "_"
        + jour.replace("-", "")
        + ".xml",
        sha256=hashlib.sha256(b).hexdigest(),
    )


def analyser(d):
    for x in lire("codage33.csv"):
        (f,) = d.glob(x["tribunal"] + "_DTA_" + x["dossier"] + "_*.xml")
        yield verifier(x, f.read_bytes())


if __name__ == "__main__":
    ecrire("justice33.csv", list(analyser(Path(sys.argv[1]))))
