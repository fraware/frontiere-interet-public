"""Trois passages légers espacés de 90 secondes sur des pages publiques."""

import json, time
from scripts.poste32 import produire, lecture
from scripts.poste33 import asn, heure


def serie():
    origine = time.monotonic()
    for i in range(3):
        time.sleep(max(0, origine + 90 * i - time.monotonic()))
        avant = asn()
        parcours = [dict(r, fin=heure()) for r in produire(lecture)]
        yield dict(numero=i, avant=avant, mesure=dict(parcours=parcours), apres=asn())


if __name__ == "__main__":
    for r in serie():
        print("SERIE36 " + json.dumps(r), flush=True)
