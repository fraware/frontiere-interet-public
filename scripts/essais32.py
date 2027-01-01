"""Reconstituer les ressources partagées à partir des archives et du registre."""

from collections import defaultdict
from pathlib import Path
import json, sys, hashlib
from urllib.parse import urlparse
from scripts.technique30 import verrous, DOSSIER, ecrire
from scripts.sondes30 import vague
from scripts.composants32 import VERSIONS

D = DOSSIER / "observations32"


def communs(sources, registre):
    apps = verrous(sources)
    index = defaultdict(set)
    for k, t in apps.items():
        for chemin, x in t.items():
            if x.get("integrity"):
                index[
                    chemin.split("node_modules/")[-1], x["version"], x["integrity"]
                ].add(k)
    for (n, v, h), s in sorted(index.items()):
        if s != set(apps):
            continue
        raw = (registre / n.replace("/", "_")).read_bytes()
        m = json.loads(raw)
        x = m["versions"][v]
        if (x["name"], x["version"], x["dist"]["integrity"]) != (n, v, h):
            raise ValueError(n)
        if n in VERSIONS:
            _, autre, digest = VERSIONS[n]
            if m["versions"][autre]["dist"]["integrity"] != "sha512-" + digest:
                raise ValueError(autre)
        depot = urlparse(x["repository"]["url"])
        if depot.hostname != "github.com":
            raise ValueError(n)
        yield dict(
            nom=n,
            version=v,
            applications=len(s),
            empreinte=h,
            distribution=urlparse(x["dist"]["tarball"]).hostname,
            compte=depot.path.split("/")[1].lower(),
            source="https://registry.npmjs.org/" + n,
            sha256=hashlib.sha256(raw).hexdigest(),
        )


def postes():
    t = {k: json.loads((D / (k + ".json")).read_bytes()) for k in ("local", "distant")}
    return list(vague({k: x["parcours"] for k, x in t.items()}))


if __name__ == "__main__":
    ecrire("communs32.csv", list(communs(Path(sys.argv[1]), Path(sys.argv[2]))))
    ecrire("postes32.csv", postes())
