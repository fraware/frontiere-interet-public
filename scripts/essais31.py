"""Apparier témoins, suppressions et restaurations à partir des journaux des machines."""

from scripts.echantillons import DOSSIER, ecrire, lire
from scripts.sondes30 import vague
import base64, json
from collections import defaultdict

D = DOSSIER / "observations31"


def charger(n):
    return json.loads((D / (n + ".json")).read_bytes())


def reprise(d):
    verrous = defaultdict(set)
    for x in lire("verrous30.csv"):
        verrous[x["application"], x["integrite"]].add(
            x["chemin"].split("node_modules/")[-1] + "@" + x["version"]
        )
    if len(d) != 3 or len({x["archive"] for t in d.values() for x in t}) != 1:
        raise ValueError("archive")
    if {t[0]["application"] for t in d.values()} != {
        x["id"] for x in lire("reprise19.csv")
    }:
        raise ValueError("applications")
    for job, t in d.items():
        nom = t[0]["application"]
        if len(t) != 13 or t[0]["mode"] != "temoin" or t[0]["etat"] != "succès":
            raise ValueError(job)
        if len({x["objet"] for x in t[1:]}) != 6:
            raise ValueError("répétition")
        for s in (True, False):
            for tercile in (1, 2, 3):
                a, b = [
                    x for x in t[1:] if x["partage"] == s and x["tercile"] == tercile
                ]
                if (
                    a["mode"] != "retrait"
                    or b["mode"] != "secours"
                    or a["application"] != nom
                    or not a["minimum"] <= a["octets"] <= a["maximum"]
                ):
                    raise ValueError(a)
                if any(
                    a[k] != b[k]
                    for k in a
                    if k not in ("mode", "donneur", "etat", "secondes")
                ):
                    raise ValueError(b)
                cle = "sha512-" + base64.b64encode(bytes.fromhex(a["objet"])).decode()
                if (
                    not verrous[nom, cle]
                    or not verrous[b["donneur"], cle]
                    or s != (nom != b["donneur"])
                ):
                    raise ValueError(cle)
                yield dict(
                    job=job,
                    application=nom,
                    commun=int(s),
                    tercile=tercile,
                    effectif=a["effectif"],
                    octets=a["octets"],
                    paquet=" ".join(sorted(verrous[nom, cle])),
                    temoin_s=t[0]["secondes"],
                    retrait=a["etat"],
                    retrait_s=a["secondes"],
                    donneur=b["donneur"],
                    secours=b["etat"],
                    secours_s=b["secondes"],
                    integrite=cle,
                )


def controles():
    d = charger("distant")
    if len(d) != 3:
        raise ValueError("postes")
    for nom, t in [("distant", d), ("ensemble", d | {"local": charger("local")})]:
        for x in vague(t):
            yield dict(groupe=nom, **x)


if __name__ == "__main__":
    ecrire("sondes31.csv", list(controles()))
    ecrire("essais31.csv", list(reprise(charger("essais"))))
