## TP 3 · Tests proposés par l'IA

Outil : Gemini
Prompt : « Écris des tests unittest pour valider_titre, changer_statut et est_en_retard » + le code de app/tickets.py (sans le README).
Mise en forme : Ruff uniquement (imports, lignes vides), aucun test modifié.

| Test proposé | Limite visée ? | Reproductible ? | Conforme à la spécification ? | Gardé ? |
|--------------|----------------|-----------------|-------------------------------|---------|
| valider_titre_valide_et_nettoye | non | oui | oui : espaces en trop supprimés | oui |
| valider_titre_limites_longueur | oui (5 et 80) | oui | oui : 5 à 80 caractères | oui |
| valider_titre_trop_court_ou_trop_long | oui (4, 81, 2 après nettoyage) | oui | oui | oui |
| valider_titre_mauvais_type | oui (None, entier) | oui | oui : TypeError | oui |
| changer_statut_transition_autorisee | non | oui | oui : copie, original inchangé | oui |
| changer_statut_transition_interdite | partiellement (2 cas sur 20) | oui | oui : ferme est définitif | oui |
| est_en_retard_dans_les_delais | oui (1 h 59) | oui, date fixe | oui | oui |
| est_en_retard_limite_exacte | oui (2 h pile) | oui, date fixe | oui : strictement après | oui |
| est_en_retard_depasse | oui (2 h 1 s) | oui, date fixe | oui | oui |

Score de mutation : IA 5/8 · ma suite avant 6/8 · ma suite après 8/8

Test contesté : aucun. Les 9 tests passent et respectent la spécification. Le danger n'était pas un test faux mais l'absence de tests : M5 (transition en_cours → ferme, jamais essayée), M7 (casse de la priorité, niveau_priorite et creer_ticket non testés) et M8 (le bug #1042 revenait : un seul niveau critique de 2 h, aucune durée de plus d'un jour).