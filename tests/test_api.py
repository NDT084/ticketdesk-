"""Tests de l'API : un vrai serveur HTTP, démarré sur un port libre."""

import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

from app import __version__, api

# Ignore un éventuel proxy du labo : on parle à 127.0.0.1
OUVREUR = build_opener(ProxyHandler({}))


class GestionnaireSilencieux(api.Gestionnaire):
    def log_message(self, *args):
        pass  # pas de journal d'accès pendant les tests


class TestApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.serveur = api.creer_serveur(0, GestionnaireSilencieux)
        cls.base = f"http://127.0.0.1:{cls.serveur.server_address[1]}"
        threading.Thread(target=cls.serveur.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.serveur.shutdown()
        cls.serveur.server_close()

    def setUp(self):
        api.TICKETS.clear()  # chaque test part d'un stockage vide

    def appeler(self, methode, chemin, corps=None):
        """Envoie une requête ; renvoie (code HTTP, réponse JSON décodée)."""
        if isinstance(corps, dict):
            corps = json.dumps(corps).encode("utf-8")
        requete = Request(self.base + chemin, data=corps, method=methode)
        try:
            with OUVREUR.open(requete, timeout=5) as reponse:
                return reponse.status, json.loads(reponse.read())
        except HTTPError as erreur:
            return erreur.code, json.loads(erreur.read())

    def test_health(self):
        code, corps = self.appeler("GET", "/health")
        self.assertEqual(code, 200)
        self.assertEqual(corps, {"statut": "ok", "version": __version__})

    def test_creer_puis_lister(self):
        nouveau = {"titre": "Wi-Fi lent", "priorite": "haute"}
        code, ticket = self.appeler("POST", "/tickets", nouveau)
        self.assertEqual(code, 201)
        self.assertEqual((ticket["id"], ticket["statut"]), (1, "ouvert"))
        code, tickets = self.appeler("GET", "/tickets")
        self.assertEqual((code, len(tickets)), (200, 1))

    def test_titre_trop_court(self):
        code, corps = self.appeler("POST", "/tickets", {"titre": "HS"})
        self.assertEqual(code, 400)
        self.assertIn("titre", corps["erreur"])
        self.assertEqual(api.TICKETS, [])
    def test_corps_invalide(self):
        for corps in (b"pas du json", b"[1, 2]"):
            with self.subTest(corps=corps):
                code, reponse = self.appeler("POST", "/tickets", corps)
                self.assertEqual(code, 400)
                self.assertIn("erreur", reponse)

    def test_routes_inconnues(self):
        cas = (("GET", "/inconnue", None), ("POST", "/health", b"{}"))
        for methode, chemin, corps in cas:
            with self.subTest(methode=methode, chemin=chemin):
                code, reponse = self.appeler(methode, chemin, corps)
                self.assertEqual(code, 404)
                self.assertEqual(reponse, {"erreur": "Route inconnue"})


    def test_corps_invalide(self):
        for corps in (b"pas du json", b"[1, 2]"):
            with self.subTest(corps=corps):
                code, reponse = self.appeler("POST", "/tickets", corps)
                self.assertEqual(code, 400)
                self.assertIn("erreur", reponse)

    def test_routes_inconnues(self):
        cas = (("GET", "/inconnue", None), ("POST", "/health", b"{}"))
        for methode, chemin, corps in cas:
            with self.subTest(methode=methode, chemin=chemin):
                code, reponse = self.appeler(methode, chemin, corps)
                self.assertEqual(code, 404)
                self.assertEqual(reponse, {"erreur": "Route inconnue"})


if __name__ == "__main__":
    unittest.main()
