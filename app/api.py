"""TicketDesk : API HTTP minimale, bibliothèque standard uniquement."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from app import __version__
from app.tickets import creer_ticket

TICKETS = []  # stockage en mémoire : données fictives, perdues à l'arrêt


class Gestionnaire(BaseHTTPRequestHandler):
    """Traite une requête HTTP et répond en JSON."""

    def repondre(self, code, donnees):
        corps = json.dumps(donnees, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corps)))
        self.end_headers()
        self.wfile.write(corps)

    def do_GET(self):
        if self.path == "/health":
            self.repondre(200, {"statut": "ok", "version": __version__})
        elif self.path == "/tickets":
            self.repondre(200, TICKETS)
        else:
            self.repondre(404, {"erreur": "Route inconnue"})

    def do_POST(self):
        if self.path != "/tickets":
            # On vide le corps avant de répondre : sinon la connexion est coupée
            # avec des octets non lus, et certains clients (Windows) voient un reset.
            self.rfile.read(int(self.headers.get("Content-Length", 0)))
            self.repondre(404, {"erreur": "Route inconnue"})
            return
        try:
            taille = int(self.headers.get("Content-Length", 0))
            donnees = json.loads(self.rfile.read(taille) or b"{}")
            if not isinstance(donnees, dict):
                raise ValueError("Le corps doit être un objet JSON")
            ticket = creer_ticket(donnees.get("titre"), donnees.get("priorite", "normale"))
        except (ValueError, TypeError) as erreur:
            self.repondre(400, {"erreur": str(erreur)})
            return
        ticket["id"] = len(TICKETS) + 1
        TICKETS.append(ticket)
        self.repondre(201, ticket)


def creer_serveur(port, gestionnaire=Gestionnaire):
    """Crée le serveur sans le démarrer ; le port 0 laisse le système en choisir un libre."""
    return ThreadingHTTPServer(("127.0.0.1", port), gestionnaire)


if __name__ == "__main__":
    port = int(os.environ.get("TICKETDESK_PORT", "8000"))
    serveur = creer_serveur(port)
    print(f"TicketDesk {__version__} écoute sur http://127.0.0.1:{port}", flush=True)
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        serveur.server_close()
