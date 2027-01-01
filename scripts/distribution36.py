"""Distribution empirique des intervalles de progression, en UTC, sans imputation."""

from datetime import datetime
import json, sys
from pathlib import Path
from scripts.campagne34 import GROUPES, FLUX


def distribution(b):
    complets = {j["jour"] for j in b["jours"] if j["complet"] and j["observes"] == 96}
    for g in GROUPES:
        for flux in FLUX:
            for seuil in (25, 50, 75):
                intervalles = []
                ecartes = 0
                for x in b["fenetres"]:
                    if (x["reseau"], x["flux"]) != (g, flux) or seuil not in x[
                        "seuils_pct"
                    ]:
                        continue
                    a, c = map(datetime.fromisoformat, (x["debut"], x["fin"]))
                    if c < a or any(
                        t.utcoffset() is None or t.utcoffset().total_seconds()
                        for t in (a, c)
                    ):
                        raise ValueError("UTC")
                    if (
                        a.date() != c.date()
                        or str(c.date()) not in complets
                        or x["quarts_ecoules"] != 1
                    ):
                        ecartes += 1
                        continue

                    def secondes(t):
                        return (
                            t.hour * 3600
                            + t.minute * 60
                            + t.second
                            + t.microsecond / 1000000
                        )

                    intervalles.append([str(c.date()), secondes(a), secondes(c)])

                def borne(i):
                    v = sorted(x[i] for x in intervalles)
                    return v[(len(v) - 1) // 2] if v else None

                yield dict(
                    reseau=g,
                    flux=flux,
                    seuil_pct=seuil,
                    jours_complets=len(complets),
                    jours_avec_signal=len({x[0] for x in intervalles}),
                    evenements=len(intervalles),
                    ecartes=ecartes,
                    mediane_inferieure_s=[borne(1), borne(2)] if intervalles else None,
                    cumul_par_quart=(
                        [
                            dict(
                                seconde=s,
                                minimum=sum(x[2] <= s for x in intervalles),
                                maximum=sum(x[1] <= s for x in intervalles),
                            )
                            for s in range(0, 86401, 900)
                        ]
                        if intervalles
                        else []
                    ),
                    intervalles=intervalles,
                )


if __name__ == "__main__":
    print(
        json.dumps(
            list(distribution(json.loads(Path(sys.argv[1]).read_text()))), indent=2
        )
    )
