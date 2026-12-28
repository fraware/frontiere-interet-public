"""Restituer les lectures masquées et examiner une relève locale. Aucun envoi."""

import csv, json, sys
from hashlib import sha256
from pathlib import Path
from datetime import date
from decimal import Decimal
from scripts.terrain11 import charger, lecture, comparer, cout


def depouiller(cle, a, b):
    index = {"A": {}, "B": {}}
    for r in cle:
        k = r["code"]
        if k in index["A"] or k in index["B"] or not k.strip():
            raise ValueError("Code répété ou vide")
        index[r["lot"]][k] = r["id"]

    def restaurer(lot, rows):
        if len(index[lot]) != 150 or set(index[lot]) != {r["code"] for r in rows}:
            raise ValueError(lot)
        out = [
            dict(
                id=index[lot][r["code"]],
                objet=r["objet"],
                domaine=r["domaine"],
                motif=r["motif"],
                incertitude=r["incertitude"],
            )
            for r in rows
        ]
        lecture(out)
        return out

    return restaurer("A", a), restaurer("B", b)


def controle_releve(r, c):
    """Indicateurs conditionnels aux déclarations du témoin. Les pièces restent à examiner."""
    if any(not v or v != v.strip() for v in r.values()) or not r:
        raise ValueError("Registre incomplet")
    if r["episode"] != c["episode"] or r["autorisation"] != "oui":
        raise ValueError("Accord ou épisode")
    if len({r[k] for k in ("equipe_source", "equipe_reprise", "temoin")}) != 3:
        raise ValueError("Rôles")
    if (
        r["lot_reference"] == r["lot_reprise"]
        or r["preuve_reference"] == r["preuve_reprise"]
    ):
        raise ValueError("Lot ou preuve réutilisé")
    dates = [date.fromisoformat(r[k]) for k in ("gel", "reference", "essai", "cloture")]
    if dates != sorted(dates) or dates[-1] > date.today():
        raise ValueError("Chronologie")
    flags = [
        r[k]
        for k in ("reference_valide", "equivalence", "livraison_acceptee", "sans_appui")
    ]
    if set(flags) - {"oui", "non"} or flags[:2] != ["oui", "oui"]:
        raise ValueError("Lot non comparable")
    n, e, maximum, duree, delai = [
        int(r[k])
        for k in ("unites", "erreurs", "maximum_erreurs", "secondes", "delai_s")
    ]
    if not (0 <= e <= n and 0 <= maximum < n and duree > 0 and delai > 0):
        raise ValueError("Mesure")
    ok = flags[2:] == ["oui", "oui"] and e <= maximum and duree <= delai
    if (c["etat"] == "autonome") != ok:
        raise ValueError("État incohérent")
    brut = cout(c)
    reference = Decimal(r["cout_routine_comparable"])
    if not reference.is_finite() or reference < 0:
        raise ValueError("Référence de coût")
    return dict(
        episode=r["episode"],
        criteres_satisfaits=ok,
        brut=str(brut),
        ecart_a_la_routine=str(brut - reference),
        etat=c["etat"],
    )


def traiter(registre, couts):
    if not registre or not couts:
        raise ValueError("Aucune observation")
    index = {r["episode"]: r for r in couts}
    if (
        len(index) != len(couts)
        or len(registre) != len(index)
        or set(index) != {r["episode"] for r in registre}
    ):
        raise ValueError("Épisodes manquants ou répétés")
    return [controle_releve(r, index[r["episode"]]) for r in registre]


if __name__ == "__main__":
    if sys.argv[1:2] == ["lectures"] and len(sys.argv) == 6:
        cle, a, b = map(charger, sys.argv[2:5])
        x, y = depouiller(cle, a, b)
        dest = Path(sys.argv[5])
        dest.mkdir()
        for nom, rows in [("A.csv", x), ("B.csv", y)]:
            with (dest / nom).open("x", encoding="utf-8-sig", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=";")
                w.writeheader()
                w.writerows(rows)
        print(
            json.dumps(
                dict(
                    bilan=comparer(x, y),
                    empreintes=[
                        sha256(Path(p).read_bytes()).hexdigest() for p in sys.argv[3:5]
                    ],
                ),
                ensure_ascii=False,
            )
        )
    elif sys.argv[1:2] == ["releve"] and len(sys.argv) == 4:
        print(json.dumps(traiter(*map(charger, sys.argv[2:])), ensure_ascii=False))
    else:
        raise SystemExit(
            "lectures cle.csv A.csv B.csv SORTIE ou releve reprise.csv couts.csv"
        )
