"""Contrôle numérique séparé des calculs du navigateur. Dépend de Node.js."""

import json, subprocess
from decimal import Decimal as D
from pathlib import Path
from random import Random


def verifier():
    src = (
        Path(__file__).resolve().parents[1] / "site_frontiere" / "couts.html"
    ).read_text()
    code = src[src.index("function simuler") : src.index("function comparer")]
    rng = Random(20261228)

    def option(i):
        return [rng.randrange(500000) for _ in range(5)] + [
            i % 101,
            rng.randrange(500000),
        ]

    cas = [[i % 10 + 1, i % 8, i % 21, option(i), option(100 - i)] for i in range(101)]
    js = (
        code
        + "\nconsole.log(JSON.stringify("
        + json.dumps(cas)
        + ".map(([n,t,s,a,b])=>simuler(n,t,s,complet(a),complet(b)))))"
    )
    obs = json.loads(subprocess.check_output(["node", "-e", js]), parse_float=D)
    for (n, t, s, a, b), row in zip(cas, obs, strict=True):
        taux = 1 + D(t) / 100
        rente = (1 - taux ** (-n)) / (taux - 1) if t else D(n)

        def cout(v):
            i, c, z, m, h, p, r = map(D, v)
            annuel = c + h + p * r / 100
            return i + m + annuel * rente + z / taux**n, annuel

        A, _ = cout(a)
        B, annuel = cout(b)
        amplitude = annuel * rente * s / 100
        attendu = dict(
            A=A,
            B=B,
            seuil=annuel + (A - B) / rente,
            bas=B - A - amplitude,
            haut=B - A + amplitude,
        )
        for k, val in attendu.items():
            if abs(row[k] - val) > D("0.000001"):
                raise ValueError((k, val, row[k]))
    return len(obs)


if __name__ == "__main__":
    print(verifier())
