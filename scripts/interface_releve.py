"""Formulaire local pour le protocole de relève. L’arbitrage reste celui de diagnostic.py."""
import argparse
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import secrets
from urllib.parse import urlsplit
import webbrowser

from scripts.capacites import ETAPES, corpus
from scripts.diagnostic import rapport, unique

PAGE = Path(__file__).resolve().parents[1] / "capacites/decision/interface.html"


def serveur():
    """Un seul point d’entrée local, aucune lecture de chemin fourni par le navigateur."""
    chemin = "/" + secrets.token_urlsafe(24)
    modele = json.dumps(dict(taches=corpus()["taches"], etapes=ETAPES,
                             date=date.today().isoformat()), ensure_ascii=False).replace("<", "\\u003c")
    page = PAGE.read_text(encoding="utf-8").replace("__MODELE__", modele).encode()

    class Formulaire(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def repondre(self, code, contenu, mime="text/plain"):
            self.send_response(code)
            self.send_header("Content-Type", mime + "; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy",
                             "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
                             "connect-src 'self'; frame-ancestors 'none'; form-action 'none'; base-uri 'none'")
            self.send_header("Content-Length", str(len(contenu)))
            self.end_headers()
            self.wfile.write(contenu)

        def autorise(self):
            return self.path == chemin and self.headers.get("Host") == urlsplit(origine).netloc

        def do_GET(self):
            if self.autorise():
                self.repondre(200, page, "text/html")
            else:
                self.repondre(404, b"")

        def do_POST(self):
            if (not self.autorise() or self.headers.get("Origin") != origine
                    or self.headers.get_content_type() != "application/json"):
                return self.repondre(403, b"")
            try:
                taille = int(self.headers.get("Content-Length", "0"))
                if not 0 < taille <= 65536:
                    return self.repondre(413, b"")
                data = json.loads(self.rfile.read(taille).decode(), object_pairs_hook=unique)
                texte = rapport(data)
            except (ValueError, OverflowError, RecursionError):
                return self.repondre(422, "Contrôler les dates, le plan, les codes et les lots distincts.".encode())
            self.repondre(200, texte.encode())

    http = ThreadingHTTPServer(("127.0.0.1", 0), Formulaire)
    origine = f"http://127.0.0.1:{http.server_port}"
    return http, origine + chemin


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sans-navigateur", action="store_true")
    args = p.parse_args()
    http, url = serveur()
    with http:
        print(url, flush=True)
        if not args.sans_navigateur:
            webbrowser.open(url)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass
