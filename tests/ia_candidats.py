import unittest
from datetime import datetime, timedelta

from app.tickets import changer_statut, est_en_retard, valider_titre


class TestTickets(unittest.TestCase):
    # --- Tests pour valider_titre ---

    def test_valider_titre_valide_et_nettoye(self):
        # Vérifie la suppression des espaces multiples et en début/fin
        resultat = valider_titre("   Panne   réseau   étage 2  ")
        self.assertEqual(resultat, "Panne réseau étage 2")

    def test_valider_titre_limites_longueur(self):
        # Exactement 5 caractères (TITRE_MIN) et 80 caractères (TITRE_MAX)
        self.assertEqual(valider_titre("a" * 5), "a" * 5)
        self.assertEqual(valider_titre("a" * 80), "a" * 80)

    def test_valider_titre_trop_court_ou_trop_long(self):
        with self.assertRaises(ValueError):
            valider_titre("abcd")  # 4 caractères
        with self.assertRaises(ValueError):
            valider_titre("   ab   ")  # 2 caractères après nettoyage
        with self.assertRaises(ValueError):
            valider_titre("a" * 81)  # 81 caractères

    def test_valider_titre_mauvais_type(self):
        with self.assertRaises(TypeError):
            valider_titre(12345)
        with self.assertRaises(TypeError):
            valider_titre(None)

    # --- Tests pour changer_statut ---

    def test_changer_statut_transition_autorisee(self):
        ticket = {"titre": "Bug imprimante", "statut": "ouvert"}
        nouveau_ticket = changer_statut(ticket, "en_cours")

        self.assertEqual(nouveau_ticket["statut"], "en_cours")
        # Vérifie que le ticket d'origine n'a pas été modifié (immutabilité)
        self.assertEqual(ticket["statut"], "ouvert")

    def test_changer_statut_transition_interdite(self):
        ticket_ouvert = {"titre": "Bug imprimante", "statut": "ouvert"}
        with self.assertRaises(ValueError):
            changer_statut(ticket_ouvert, "resolu")  # Doit passer par 'en_cours'

        ticket_ferme = {"titre": "Bug imprimante", "statut": "ferme"}
        with self.assertRaises(ValueError):
            changer_statut(ticket_ferme, "ouvert")  # Aucun retour possible depuis 'ferme'

    # --- Tests pour est_en_retard ---

    def test_est_en_retard_dans_les_delais(self):
        debut = datetime(2026, 12, 15, 10, 0)
        # Niveau 4 (critique) -> délai de 2h
        maintenant = debut + timedelta(hours=1, minutes=59)
        self.assertFalse(est_en_retard(debut, maintenant, 4))

    def test_est_en_retard_limite_exacte(self):
        debut = datetime(2026, 12, 15, 10, 0)
        # Exactement 2h : pas encore en retard car dépassement strict (>)
        maintenant = debut + timedelta(hours=2)
        self.assertFalse(est_en_retard(debut, maintenant, 4))

    def test_est_en_retard_depasse(self):
        debut = datetime(2026, 12, 15, 10, 0)
        # 2h et 1 seconde pour un niveau 4 (délai 2h)
        maintenant = debut + timedelta(hours=2, seconds=1)
        self.assertTrue(est_en_retard(debut, maintenant, 4))


if __name__ == "__main__":
    unittest.main()
