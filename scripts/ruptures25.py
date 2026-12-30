"""États répétés, silences et chutes collectives sur un parc invariant."""

from datetime import datetime
from pathlib import Path
import sys
from scripts.irve23 import parc
from scripts.heures23 import indicateurs, lire_heures
from scripts.echantillons import ecrire


def ruptures(ids, rows):
    list(indicateurs(ids, rows))
    debut = [None] * len(ids)
    silence = debut.copy()
    dernier = None
    reseaux = {
        r: [i for i, k in enumerate(ids) if k.startswith(r)]
        for r in sorted(set(k[:5] for k in ids))
    }
    precedent = {}
    for x in rows:
        t = datetime.fromisoformat(x["fin"])
        if dernier is None or (t - dernier).total_seconds() > 5400 or "erreur" in x:
            debut = [None] * len(ids)
            silence = debut.copy()
            precedent = {}
        if "erreur" in x:
            dernier = None
            yield dict(
                fin=x["fin"],
                reseau="tous",
                etat=x["erreur"],
                parc=len(ids),
                recents="",
                hors_frais="",
                perte_collective="",
                **{
                    f"{cle}_{h}h": ""
                    for h in (6, 12, 24, 72)
                    for cle in ("hors", "silence")
                },
            )
            continue
        if dernier is None or (t - dernier).total_seconds() > 5400:
            origine = t
        dernier = t
        for i, (e, f) in enumerate(zip(x["etats"], x["moins_une_heure"], strict=True)):
            debut[i] = (debut[i] or t) if e == "H" and f == "1" else None
            silence[i] = (silence[i] or t) if f in "0-" else None
        for r, indices in reseaux.items():
            n = len(indices)
            frais = sum(x["moins_une_heure"][i] == "1" for i in indices)
            valeurs = {}
            for h in (6, 12, 24, 72):
                seuil = h * 3600
                for cle, s in [("hors", debut), ("silence", silence)]:
                    valeurs[f"{cle}_{h}h"] = (
                        sum(
                            s[i] is not None and (t - s[i]).total_seconds() >= seuil
                            for i in indices
                        )
                        if (t - origine).total_seconds() >= seuil
                        else ""
                    )
            yield dict(
                fin=x["fin"],
                reseau=r,
                etat="lecture",
                parc=n,
                recents=frais,
                hors_frais=sum(debut[i] is not None for i in indices),
                perte_collective=(
                    int(precedent[r] >= 0.8 * n and frais <= 0.2 * n)
                    if r in precedent
                    else ""
                ),
                **valeurs,
            )
            precedent[r] = frais


def fige():
    for h, cycle in [(18, 24), (19, 24), (22, 25)]:
        yield Path(f"demande/coupes{cycle}/2026-12-30/{h}.jsonl")


def produire():
    import tempfile, shutil

    with tempfile.TemporaryDirectory() as d:
        for p in fige():
            q = Path(d) / p.parent.name
            q.mkdir(exist_ok=True)
            shutil.copyfile(p, q / p.name)
        return list(
            lire_heures(Path(d), datetime.fromisoformat("2026-12-30T22:39:00+00:00"))
        )


if __name__ == "__main__":
    rows = (
        produire()
        if len(sys.argv) == 1
        else list(lire_heures(Path(sys.argv[1]), datetime.fromisoformat(sys.argv[2])))
    )
    ecrire("ruptures25.csv", list(ruptures(parc(Path("demande/etats22.csv")), rows)))
