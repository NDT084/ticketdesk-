"""Tests unitaires des règles métier de TicketDesk."""

import unittest
from datetime import datetime, timedelta

from app.tickets import (
    TITRE_MAX,
    TITRE_MIN,
    changer_statut,
    creer_ticket,
    est_en_retard,
    valider_titre,
)


class TestValiderTitre(unittest.TestCase):
    def test_titre_nettoye(self):
        # Arrange : un titre saisi avec des espaces en trop
        brut = "   Imprimante   HS  "
        # Act
        titre = valider_titre(brut)
        # Assert
        self.assertEqual(titre, "Imprimante HS")

    def test_longueurs_limites_acceptees(self):
        for longueur in (TITRE_MIN, TITRE_MAX):
            with self.subTest(longueur=longueur):
                self.assertEqual(len(valider_titre("a" * longueur)), longueur)

    def test_longueurs_limites_refusees(self):
        for longueur in (0, TITRE_MIN - 1, TITRE_MAX + 1):
            with self.subTest(longueur=longueur):
                with self.assertRaises(ValueError):
                    valider_titre("a" * longueur)

    def test_longueur_comptee_apres_nettoyage(self):
        with self.assertRaises(ValueError):
            valider_titre("   HS!   ")

    def test_type_invalide(self):
        for valeur in (None, 42, ["Imprimante HS"]):
            with self.subTest(valeur=valeur):
                with self.assertRaises(TypeError):
                    valider_titre(valeur)

    def test_limites_litterales_de_la_specification(self):
        # Valeurs écrites en dur, tirées du README : 5 à 80 caractères
        for longueur in (5, 80):
            with self.subTest(acceptee=longueur):
                self.assertEqual(len(valider_titre("a" * longueur)), longueur)
        for longueur in (4, 81):
            with self.subTest(refusee=longueur):
                with self.assertRaises(ValueError):
                    valider_titre("a" * longueur)


class TestCreerTicket(unittest.TestCase):
    def setUp(self):
        self.ticket = creer_ticket("Imprimante HS", " Haute ")

    def test_statut_initial(self):
        self.assertEqual(self.ticket["statut"], "ouvert")

    def test_priorite_normalisee_et_delai(self):
        self.assertEqual(self.ticket["priorite"], "haute")
        self.assertEqual(self.ticket["niveau"], 3)
        self.assertEqual(self.ticket["delai_heures"], 8)

    def test_priorite_par_defaut(self):
        self.assertEqual(creer_ticket("Écran noir")["priorite"], "normale")

    def test_priorite_inconnue(self):
        with self.assertRaisesRegex(ValueError, "Priorité inconnue"):
            creer_ticket("Imprimante HS", "urgente")

    def test_priorite_non_texte(self):
        with self.assertRaises(TypeError):
            creer_ticket("Imprimante HS", 3)


class TestChangerStatut(unittest.TestCase):
    def setUp(self):
        self.ticket = creer_ticket("Imprimante HS")

    def test_transition_autorisee(self):
        nouveau = changer_statut(self.ticket, "en_cours")
        self.assertEqual(nouveau["statut"], "en_cours")

    def test_ticket_original_inchange(self):
        changer_statut(self.ticket, "en_cours")
        self.assertEqual(self.ticket["statut"], "ouvert")

    def test_transitions_interdites(self):
        ferme = {**self.ticket, "statut": "ferme"}
        cas = (
            (self.ticket, "resolu"),
            (ferme, "ouvert"),
            (self.ticket, "inconnu"),
        )
        for ticket, nouveau in cas:
            with self.subTest(depart=ticket["statut"], arrivee=nouveau):
                with self.assertRaisesRegex(ValueError, "Transition interdite"):
                    changer_statut(ticket, nouveau)

    def test_table_complete_des_transitions(self):
        # Table écrite en dur d'après le README, sans importer TRANSITIONS
        autorisees = {
            "ouvert": {"en_cours", "ferme"},
            "en_cours": {"ouvert", "resolu"},
            "resolu": {"en_cours", "ferme"},
            "ferme": set(),
        }
        arrivees = ["ouvert", "en_cours", "resolu", "ferme", "inconnu"]
        for depart, permises in autorisees.items():
            for arrivee in arrivees:
                with self.subTest(depart=depart, arrivee=arrivee):
                    ticket = {**self.ticket, "statut": depart}
                    if arrivee in permises:
                        self.assertEqual(changer_statut(ticket, arrivee)["statut"], arrivee)
                    else:
                        with self.assertRaisesRegex(ValueError, "Transition interdite"):
                            changer_statut(ticket, arrivee)


class TestEstEnRetard(unittest.TestCase):
    OUVERT = datetime(2026, 12, 15, 10, 0, 0)

    def test_avant_echeance(self):
        maintenant = self.OUVERT + timedelta(hours=1, minutes=59)
        self.assertFalse(est_en_retard(self.OUVERT, maintenant, 4))

    def test_pile_a_echeance(self):
        maintenant = self.OUVERT + timedelta(hours=2)
        self.assertFalse(est_en_retard(self.OUVERT, maintenant, 4))

    def test_une_seconde_apres_echeance(self):
        maintenant = self.OUVERT + timedelta(hours=2, seconds=1)
        self.assertTrue(est_en_retard(self.OUVERT, maintenant, 4))

    def test_basse_ouvert_depuis_quatre_jours(self):
        # Régression · ticket #1042 : délai de 72 h, ouvert depuis 96 h
        maintenant = self.OUVERT + timedelta(days=4)
        self.assertTrue(
            est_en_retard(self.OUVERT, maintenant, 1),
            "Un ticket de priorité basse ouvert depuis 96 h doit être en retard",
        )


if __name__ == "__main__":
    unittest.main()
