"""Décision sur seuil avec un budget global d'erreurs parmi les observations."""

from scripts.echantillons import lire, ecrire


def estimations(t, seuil=95):
    if not 0 <= seuil <= 100:
        raise ValueError(seuil)
    for h, delta in sorted(
        {(int(r["heures"]), int(r["ecart"])) for r in t}, reverse=True
    ):
        v = [x for x in t if int(x["heures"]) == h and int(x["ecart"]) == delta]
        if (
            len(v) != len(set(x["reseau"] for x in v))
            or len(v) != 6
            or len({x["fin"] for x in v}) != 1
        ):
            raise ValueError("strates")
        n, s, f, a, b = [
            sum(int(x[k]) for x in v)
            for k in ("parc", "service", "hors", "bas", "haut")
        ]
        if n != 5179 or not s <= a <= b <= n - f:
            raise ValueError("effectifs")
        for budget in (0, 10, 50):
            lo = a - min(budget, s)
            hi = b + min(budget, f)
            decision = (
                "atteint"
                if 100 * lo >= n * seuil
                else "non atteint" if 100 * hi < n * seuil else "indéterminé"
            )
            yield dict(
                heures=h,
                ecart=delta,
                erreurs=budget,
                effectif=n,
                classables=s + f,
                service=s,
                bas=lo,
                haut=hi,
                minimax_pct=round(50 * (lo + hi) / n, 6),
                rayon_points=round(50 * (hi - lo) / n, 6),
                seuil_pct=seuil,
                decision=decision,
            )


if __name__ == "__main__":
    ecrire("estimation32.csv", list(estimations(lire("disponibilite32.csv"))))
