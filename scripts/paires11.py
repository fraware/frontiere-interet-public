"""Reconstituer les déclarations et exclure les clés en conflit."""

from scripts.fonctions_achats import CLASSES
from scripts.echantillons import ecrire, DOSSIER
from scripts.suivi_sepia import normaliser
from pathlib import Path
from collections import defaultdict, Counter
from datetime import date
from hashlib import sha256
from decimal import Decimal
from fractions import Fraction
import sys, re, json, itertools

FONCTIONS = {
    **CLASSES,
    "nettoyage de locaux": ("nettoyage", "locaux|batiments"),
    "entretien des espaces verts": ("entretien", "espaces verts"),
    "entretien des ascenseurs": ("entretien|maintenance", "ascenseur"),
    "assurance automobile": ("assurance", "flotte|parc automobile"),
    "assurance dommages aux biens": ("assurance", "dommages aux biens"),
    "assurance responsabilité civile": ("assurance", "responsabilite civile"),
    "contrôle technique de construction": (
        "controle technique",
        "construction|rehabilitation",
    ),
    "maintenance de chauffage": ("maintenance|entretien", "chauffage|chaufferie"),
    "repas en liaison froide": ("repas", "liaison froide"),
    "entretien de voirie": ("entretien", "voirie"),
    "analyses d’eau": ("analyse", "eau potable"),
}
FONCTIONS["maintenance patrimoine"] = ("extincteur", "maintenance|verification")
FONCTIONS["maintenance des extincteurs"] = FONCTIONS.pop("maintenance patrimoine")


def flux(base):
    for m, doc in sorted(json.loads((DOSSIER / "decp.json").read_text()).items()):
        if m.startswith("2025-"):
            data = (base / f"decp-{m}.json").read_bytes()
            if sha256(data).hexdigest() != doc["extrait"]["sha256"]:
                raise ValueError(m)
            for i, r in enumerate(
                json.loads(data, parse_float=Decimal)["marches"]["marche"], 1
            ):
                yield m, i, r


def identite(r):
    t = [x.get("titulaire") or {} for x in r.get("titulaires") or []]
    if not t or any(
        x.get("typeIdentifiant") != "SIRET"
        or not re.fullmatch("[0-9]{14}", str(x.get("id")))
        for x in t
    ):
        return None
    return (
        r["acheteur"]["id"],
        r.get("dateNotification"),
        normaliser(r.get("objet") or ""),
        r.get("montant"),
        r.get("dureeMois"),
        r.get("procedure"),
        r.get("nature"),
        str(r.get("codeCPV")).split("-")[0],
        tuple(sorted(str(x["id"]) for x in t)),
    )


def choisir(flux, *, conditions=None, nombre=50, fonctions=FONCTIONS):
    groupes = defaultdict(dict)
    for m, i, r in flux:
        s = str((r.get("acheteur") or {}).get("id"))
        if r.get("id") and re.fullmatch("[0-9]{14}", s):
            signature = identite(r)
            if conditions and signature is not None:
                economie = conditions(r)
                signature = signature + (economie,) if economie else None
            groupes[s[:9], r["id"]].setdefault(signature, []).append(f"{m}/{i}")
    print(len(groupes), sum(len(x) > 1 for x in groupes.values()), flush=True)
    classes = defaultdict(list)
    for (s, k), g in groupes.items():
        if len(g) != 1 or None in g:
            continue
        (a, d, o, x, h, p, n, c, t, *supp), sources = next(iter(g.items()))
        if not (
            str(d).startswith("2025-")
            and (x or 0) >= 10000
            and (h or 0) > 0
            and p
            and n
            and re.fullmatch("[0-9]{8}", c)
        ):
            continue
        for f, motifs in fonctions.items():
            if all(re.search(m, o) for m in motifs):
                classes[f, h, p, n, c, tuple(supp)].append(
                    dict(
                        siret=a,
                        marche=k,
                        notification=d,
                        objet=o,
                        montant=x,
                        titulaires=" ".join(t),
                        sources=" ".join(sources),
                        **(
                            dict(
                                zip(
                                    ("forme", "technique", "prix", "execution"), supp[0]
                                )
                            )
                            if supp
                            else {}
                        ),
                    )
                )
                break
    candidats = defaultdict(list)
    for (f, h, p, n, c, _), g in classes.items():
        for a, b in itertools.combinations(g, 2):
            if (
                a["siret"][:9] == b["siret"][:9]
                or a["objet"] == b["objet"]
                or set(x[:9] for x in a["titulaires"].split())
                & set(x[:9] for x in b["titulaires"].split())
            ):
                continue
            j = abs(
                (
                    date.fromisoformat(a["notification"])
                    - date.fromisoformat(b["notification"])
                ).days
            )
            x, y = sorted([a["montant"], b["montant"]])
            if j <= 180 and y <= 2 * x:
                candidats[f].append(
                    (
                        Fraction(y) / Fraction(x),
                        j,
                        a["sources"],
                        b["sources"],
                        h,
                        p,
                        n,
                        c,
                        a,
                        b,
                    )
                )
    vus = set()
    rows = []
    while len(rows) < 2 * nombre:
        avant = len(rows)
        for f in sorted(candidats):
            for _, j, _, _, h, p, n, c, a, b in sorted(candidats[f]):
                ids = {a["siret"][:9], b["siret"][:9]}
                if ids & vus:
                    continue
                vus.update(ids)
                num = len(rows) // 2 + 1
                for r in (a, b):
                    rows.append(
                        dict(
                            paire=num,
                            fonction=f,
                            mois=h,
                            procedure=p,
                            nature=n,
                            cpv=c,
                            jours=j,
                            **r,
                        )
                    )
                break
            if len(rows) == 2 * nombre:
                break
        if avant == len(rows):
            break
    print(Counter(r["fonction"] for r in rows))
    return rows


if __name__ == "__main__":
    ecrire("appariements.csv", choisir(flux(Path(sys.argv[1]))))
