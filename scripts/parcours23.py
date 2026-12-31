"""Tester une navigation documentaire publique par deux GET, sans session ni saisie."""

from scripts.echantillons import lire, ecrire
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
from datetime import datetime, timezone
import re, hashlib, sys, subprocess


class Page(HTMLParser):
    def __init__(self, b):
        super().__init__()
        self.liens = []
        self.title = ""
        self.h1 = ""
        self.section = None
        self.feed(b.decode("utf-8", "replace"))

    def handle_starttag(self, k, attrs):
        if k == "a":
            self.liens.append(dict(attrs).get("href") or "")
        if k in ("title", "h1"):
            self.section = k

    def handle_endtag(self, k):
        if self.section == k:
            self.section = None

    def handle_data(self, d):
        if self.section:
            setattr(self, self.section, getattr(self, self.section) + d.strip())


def pages(p):
    for x in lire("http23.csv"):
        if x["type"] != "site" or x["code"] != "200":
            continue
        b = (p / (hashlib.sha256(x["url"].encode()).hexdigest() + ".bin")).read_bytes()
        assert hashlib.sha256(b).hexdigest() == x["empreinte"]
        yield x, Page(b)


CIBLES = {
    "oilhi": ("/blog/", "blog|actualité"),
    "données-et-territoires": ("/toolbox/grist/", "grist"),
    "services-web-anct": ("/accompagnement-en-ingenierie-sur-mesu", "ingénierie"),
    "data.etat": ("/tutoriels/budget/", "budget"),
    "suite-numerique": ("/produits/visio", "visio"),
    "faritas": ("/tags/csv/", "csv"),
    "deveco": ("/tutoriels", "tutoriel"),
}


def tester(p):
    vues = {x["id"]: page for x, page in pages(p)}
    for x in lire("http23.csv"):
        if x["type"] != "site":
            continue
        i = x["id"]
        r = dict(
            id=i,
            entree=x["code"],
            cible="",
            instant="",
            code="",
            titre="",
            sha256="",
            etat="pas de parcours retenu",
        )
        if i in vues and i in CIBLES:
            debut, mot = CIBLES[i]
            liens = [
                u
                for u in vues[i].liens
                if u.startswith(debut) and not re.search("[?#]", u)
            ]
            if liens:
                url = urljoin(x["destination"], liens[0])
                assert urlsplit(url).netloc == urlsplit(x["destination"]).netloc
                q = subprocess.run(
                    [
                        "curl",
                        "-sS",
                        "--proto",
                        "=https",
                        "--max-time",
                        "30",
                        "--max-filesize",
                        "6000000",
                        "-w",
                        "%{response_code}",
                        url,
                    ],
                    capture_output=True,
                )
                b = q.stdout[:-3]
                code = q.stdout[-3:].decode()
                page = Page(b)
                titre = " ".join(page.title.split())[:130]
                ok = (
                    not q.returncode
                    and code == "200"
                    and titre != x["titre"]
                    and re.search(mot, titre + " " + page.h1, re.I)
                )
                r.update(
                    cible=url,
                    instant=datetime.now(timezone.utc).isoformat(),
                    code=code,
                    titre=titre,
                    sha256=hashlib.sha256(b).hexdigest(),
                    etat="navigation vérifiée" if ok else "non confirmé",
                )
        yield r


if __name__ == "__main__":
    ecrire("parcours23.csv", list(tester(Path(sys.argv[1]))))
