"""Observations publiées à Paris. Aucun statut ne mesure des kWh."""

from pathlib import Path
import csv, hashlib, json, sys
from datetime import datetime
from collections import Counter
from scripts.echantillons import ecrire


def relire(d, m, f, sep):
    p = d / "irve" / f
    if hashlib.sha256(p.read_bytes()).hexdigest() != m["irve/" + f]["sha256"]:
        raise ValueError(f)
    with p.open(encoding="utf-8-sig", newline="") as h:
        return list(csv.DictReader(h, delimiter=sep))


def uniques(rows, champ):
    c = Counter(x[champ] for x in rows)
    return {r[champ]: r for r in rows if r[champ] and c[r[champ]] == 1}


def apparier(d):
    m = {
        k: v
        for i in [1, 2]
        for k, v in json.loads((d / f"ev{i}.json").read_text()).items()
    }
    stat = relire(d, m, "statique.csv", ";")
    local = uniques(stat, "id_pdc_local")
    iti = uniques(stat, "id_pdc_itinerance")
    precedents = {}
    for i in [1, 2]:
        source = f"belib{i}.csv"
        b = relire(d, m, source, ";")
        q = uniques(relire(d, m, f"amont{i}.csv", ","), "id_pdc_itinerance")
        if len(uniques(b, "id_pdc")) != len(b):
            raise ValueError("identifiants locaux")
        for r in sorted(b, key=lambda x: x["id_pdc"]):
            k = r["id_pdc"]
            ident = local.get(k, {}).get("id_pdc_itinerance", "")
            if ident not in iti:
                ident = ""
            t = datetime.fromisoformat(r["last_updated"])
            if not t.tzinfo or t > datetime.fromisoformat(m["irve/" + source]["fin"]):
                raise ValueError(k)
            old = precedents.get(k)
            av = (
                "initial"
                if not old
                else (
                    "avance"
                    if t > old[0]
                    else (
                        "recul"
                        if t < old[0]
                        else "répétition" if old[1] == r["statut_pdc"] else "conflit"
                    )
                )
            )
            precedents[k] = t, r["statut_pdc"]
            z = q.get(ident, {})
            etat = r["statut_pdc"]
            concordance = "non comparable"
            if (
                z
                and etat in ("Disponible", "Occupé (en charge)")
                and z["occupation_pdc"] in ("occupe", "libre")
            ):
                concordance = (
                    "accord"
                    if (etat == "Disponible") == (z["occupation_pdc"] == "libre")
                    else "écart"
                )
            yield dict(
                vague=i,
                local=k,
                itinerance=ident,
                instant=t.isoformat(),
                statut=etat,
                variation=av,
                instant_amont=z.get("horodatage", ""),
                occupation=z.get("occupation_pdc", ""),
                comparaison=concordance,
            )


if __name__ == "__main__":
    rows = list(apparier(Path(sys.argv[1])))
    ecrire("belib35.csv", rows)
    for i in [1, 2]:
        a = [r for r in rows if r["vague"] == i]
        print(
            i,
            len(a),
            sum(bool(x["itinerance"]) for x in a),
            sum(bool(x["instant_amont"]) for x in a),
            sum(bool(x["itinerance"]) and x["statut"].startswith("Occupé") for x in a),
            Counter(x["comparaison"] for x in a),
            Counter(x["variation"] for x in a),
        )
