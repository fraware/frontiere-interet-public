"""Actualisation hebdomadaire autonome du seul volet de veille, dans une copie avant publication."""

import json, re, sys, unicodedata, subprocess
from urllib.parse import urlencode
from datetime import date, timedelta
from pathlib import Path
from hashlib import sha256
from concurrent.futures import ThreadPoolExecutor

URL = "https://boamp-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/boamp"
ORIGINE = date(2026, 10, 1)
FILTRES = [
    (
        "IA",
        "intelligence artificielle|machine learning|apprentissage automatique|\\bia\\b|\\bi a\\b|deep learning|apprentissage profond",
    ),
    ("Santé", "imagerie medicale|telemedecine"),
    ("Télérelève", "telereleve|tele releve"),
    ("Recharge", "bornes? de recharge|\\birve\\b|infrastructures? de recharge"),
    ("Géomatique", "\\blidar\\b|photogrammetrie"),
    (
        "IA",
        "\\b(chatbot|ia[g]|llms?|gpt|ia generative|agents? conversationnels?|grands? modeles? de langage)\\b|intelligences artificielles",
    ),
    (
        "Santé",
        "teleconsultation|teleexpertise|teleradiologie|imageries medicales|tele medecine",
    ),
    ("Télérelève", "releve a distance|telecomptage|radio ?releve|telerelecture"),
    (
        "Recharge",
        "recharge (de |des |pour |pour les |pour des )?vehicules|stations? de recharge|points? de recharge",
    ),
    (
        "Recharge",
        r"\bservices? de recharge ouverts?\b(?=.*(?:vehicule|electriqu|mobilite|hybride))",
    ),
    ("Géomatique", "lasergrammetrie|photogrammetriqu|nuages? de points|lidars"),
]


def lire(url):
    return json.loads(
        subprocess.check_output(
            ["curl", "-fsSL", "--max-time", "90", "--retry", "2", url]
        )
    )


def semaine(debut, fin, cache=None):
    q = dict(
        select="idweb,dateparution,nomacheteur,objet,nature,etat,datelimitereponse",
        where=f"dateparution>=date'{debut}' AND dateparution<=date'{fin}'",
        order_by="dateparution,idweb",
    )
    if cache:
        rows = json.loads((cache / str(debut)).read_bytes())
        n = len(rows)
    else:
        n = lire(URL + "/records?" + urlencode(dict(q, limit=1)))["total_count"]
        rows = lire(URL + "/exports/json?" + urlencode(q))
    if len(rows) != n or len({r["idweb"] for r in rows}) != n:
        raise ValueError((debut, n, len(rows)))
    out = []
    for r in rows:
        k = r["idweb"]
        if (
            not re.fullmatch(r"\d{2}-\d+", k)
            or not debut <= date.fromisoformat(r["dateparution"]) <= fin
        ):
            raise ValueError(k)
        t = re.sub(
            "[^a-z0-9]+",
            " ",
            "".join(
                c
                for c in unicodedata.normalize("NFKD", (r["objet"] or "").casefold())
                if not unicodedata.combining(c)
            ),
        )
        for s, m in FILTRES:
            match = re.search(m, t)
            if not match:
                continue
            out.append(
                dict(
                    id=k,
                    date=r["dateparution"],
                    secteur=s,
                    objet=r["objet"],
                    acheteur=r["nomacheteur"] or "",
                    nature=r["nature"] or "",
                    etat=r["etat"] or "",
                    echeance=r["datelimitereponse"] or "",
                    motif=match[0],
                    lecture=(
                        "à arbitrer"
                        if match[0] in ("ia", "i a", "gpt")
                        else "repérage automatique"
                    ),
                    source="https://www.boamp.fr/pages/avis/?q=idweb:" + k,
                )
            )
            break
    return n, out


def ecrire(path, obj):
    data = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode()
    path.write_bytes(data)
    return sha256(data).hexdigest()


def actualiser(api, fin, cache=None):
    idx = json.loads((api / "index.json").read_bytes())
    p = api / "veille.json"
    avant = json.loads(p.read_bytes()) if p.exists() else []
    if p.exists() and sha256(p.read_bytes()).hexdigest() != idx["veille"]["sha256"]:
        raise ValueError("Empreinte antérieure")
    ancien = idx.get("veille", {})
    if not ORIGINE <= fin < date.today() or str(fin) < ancien.get("fin", ""):
        raise ValueError(fin)
    # Relire les deux dernières semaines complètes et le fragment en cours.
    depart = max(
        ORIGINE,
        date.fromisoformat(ancien.get("fin", str(ORIGINE))) - timedelta(days=14),
    )
    debut = ORIGINE + timedelta(days=((depart - ORIGINE).days // 7) * 7)
    dates = [debut + timedelta(days=i) for i in range(0, (fin - debut).days + 1, 7)]
    volumes = {k: v for k, v in ancien.get("volumes", {}).items() if k < str(debut)}
    rows = [r for r in avant if r["date"] < str(debut)]
    with ThreadPoolExecutor(3) as pool:
        for d, (n, part) in zip(
            dates,
            pool.map(
                lambda d: semaine(d, min(d + timedelta(days=6), fin), cache), dates
            ),
        ):
            volumes[str(d)] = n
            rows.extend(part)
    rows.sort(key=lambda r: (r["date"], r["id"]), reverse=True)
    a, b = [{r["id"]: r for r in t} for t in (avant, rows)]
    if not rows or len(b) != len(rows) or len(a) != len(avant):
        raise ValueError("Sélection vide ou doublon")
    if len(a.keys() - b.keys()) > max(5, len(a) // 10):
        raise ValueError("Retraits à examiner")
    if a == b and ancien.get("fin") == str(fin) and ancien.get("volumes") == volumes:
        return
    modifications = [
        dict(
            id=k,
            operation=(
                "entrée" if k not in a else "sortie" if k not in b else "révision"
            ),
        )
        for k in sorted(a.keys() | b.keys())
        if a.get(k) != b.get(k)
    ]
    idx["veille"] = dict(
        titre="Veille depuis octobre 2026",
        fichier=p.name,
        lignes=len(rows),
        champs=list(rows[0]),
        sha256=ecrire(p, rows),
        fin=str(fin),
        volumes=volumes,
    )
    idx["changements"] = dict(
        titre="Dernières modifications de la veille",
        fichier="changements.json",
        lignes=len(modifications),
        champs=["id", "operation"],
        sha256=ecrire(api / "changements.json", modifications),
        fin=str(fin),
    )
    ecrire(api / "index.json", idx)
    print(str(fin), sum(volumes.values()), len(rows), len(modifications))


if __name__ == "__main__":
    actualiser(
        Path(sys.argv[1]),
        (
            date.fromisoformat(sys.argv[2])
            if len(sys.argv) > 2
            else date.today() - timedelta(days=1)
        ),
        Path(sys.argv[3]) if len(sys.argv) > 3 else None,
    )
