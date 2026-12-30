"""Conserver chaque rectificatif et distinguer date révisée et date initiale."""

from scripts.echantillons import lire, ecrire
from scripts.suivi_sepia import normaliser
from pathlib import Path
from datetime import date
import json, re, hashlib, sys

MOIS = "janvier fevrier mars avril mai juin juillet aout septembre octobre novembre decembre".split()
DATE = re.compile(
    r"\b(\d{1,2})(?:er)? (\d{1,2}|" + "|".join(MOIS) + r") (2022|22)(?!\d)"
)


def mentions(s):
    for m in DATE.finditer(normaliser(s)):
        j, v, _ = m.groups()
        try:
            yield date(
                2022, int(v) if v.isdigit() else MOIS.index(v) + 1, int(j)
            ).isoformat()
        except ValueError:
            continue


def produire(p):
    ids = {x["avis"] for x in lire("formulaires24.csv") if not x["limite"]}
    for k in sorted(
        {
            x["idweb"]
            for x in json.loads((p / "dates").read_text())
            if x["nature"] == "RECTIFICATIF"
        }
    ):
        b = (p / "lies" / (k + ".json")).read_bytes()
        d = json.loads(b)
        if d["idweb"] != k or d["nature"] != "RECTIFICATIF":
            raise ValueError(k)
        t = (
            json.loads(d["donnees"])
            .get("RENSEIGNEMENTS_COMPLEMENTAIRES", {})
            .get("RENS_COMPLEMENT", "")
        )
        u = normaliser(t)
        m = re.search(r"limite|report|prorog|reception|prolong|remise|plis|dlro", u)
        a = u[m.start() : m.start() + 300] if m else ""
        if k == "22-100201":
            a = u[-80:]
        dates = list(mentions(a))
        choix = dates[-1] if dates else ""
        if (
            k[3:]
            in "102179 104836 123480 22171 25236 27962 30215 54890 65469 73014 73803 86399 98164".split()
        ):
            choix = dates[0]
        if k in {"22-78118", "22-20511"}:
            choix = dates[1]
        if k == "22-117608" and "9/27/2022" in t:
            choix = "2022-09-27"
        if k in {"22-148556", "22-34384", "22-102260", "22-78674"}:
            choix = ""
        if choix and (
            choix <= d["dateparution"]
            or not re.search("offres|plis|dlro|date de remise", u)
        ):
            raise ValueError((k, choix))
        for origine in sorted(ids.intersection(d["annonce_lie"])):
            yield dict(
                origine=origine,
                avis=k,
                publication=d["dateparution"],
                dates=" ".join(dates),
                revision=choix,
                fin=d["datefindiffusion"],
                sha256=hashlib.sha256(b).hexdigest(),
            )


def bilan(t):
    for r in lire("formulaires24.csv"):
        if r["limite"]:
            continue
        u = sorted(
            [x for x in t if x["origine"] == r["avis"]], key=lambda x: x["publication"]
        )
        derniers = [x for x in u if x["publication"] == u[-1]["publication"]]
        k = derniers[0] if len(derniers) == 1 else {}
        yield dict(
            avis=r["avis"],
            rectificatifs=len(u),
            dernier=k.get("avis", ""),
            revision=k.get("revision", ""),
            limite_initiale="",
            ecart_diffusion=int(k["revision"] != k["fin"]) if k.get("revision") else "",
        )


if __name__ == "__main__":
    t = list(produire(Path(sys.argv[1])))
    ecrire("rectificatifs25.csv", t)
    ecrire("reports25.csv", list(bilan(t)))
