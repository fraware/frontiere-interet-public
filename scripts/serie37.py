"""Huit passages légers espacés de 120 secondes sur des pages publiques."""

import json, time
from scripts.poste32 import produire, lecture
from scripts.poste33 import asn, heure


def serie():
    origine = time.monotonic()
    for i in range(8):
        time.sleep(max(0, origine + 120 * i - time.monotonic()))
        avant = asn()
        parcours = [dict(r, fin=heure()) for r in produire(lecture)]
        yield dict(numero=i, avant=avant, mesure=dict(parcours=parcours), apres=asn())


if __name__ == "__main__":
    for r in serie():
        print("SERIE37 " + json.dumps(r), flush=True)
