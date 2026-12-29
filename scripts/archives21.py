"""Conserver les avis initiaux potentiellement liés aux réseaux, avec contrôle du jour."""

from scripts.suivi_sepia import journee, BASE, normaliser
import datetime as dt, re, json, sys


def extraire():
    d = dt.date(2019, 10, 1)
    while d <= dt.date(2026, 9, 30):
        rows, h = journee(BASE, d)
        for x in rows:
            if (
                x["etat_avis"] == "INITIAL"
                and x["acheteur"]
                and re.search(
                    r"r[eé]seau|[eé]clairage public|assainissement|bornes de recharge|eau potable|irve|signalisation lumineuse",
                    x["objet"] or "",
                    re.I | re.UNICODE,
                )
            ):
                yield {**x, "sha": h}
        d += dt.timedelta(days=1)


if __name__ == "__main__":
    for x in extraire():
        print(json.dumps(x, ensure_ascii=False))
