"""Relever uniquement l'ASN de sortie déclaré par le service de contrôle."""

import json, re, subprocess
from scripts.poste32 import collecter, heure


def asn():
    p = subprocess.run(
        [
            "curl",
            "-fsSL",
            "--max-time",
            "12",
            "--max-filesize",
            "1024",
            "https://ipinfo.io/org",
        ],
        capture_output=True,
    )
    m = re.match(rb"^(AS[0-9]+)\b", p.stdout)
    return dict(heure=heure(), asn=m[1].decode() if m and not p.returncode else None)


if __name__ == "__main__":
    a = asn()
    x = collecter()
    print(json.dumps(dict(avant=a, mesure=x, apres=asn()), ensure_ascii=False))
