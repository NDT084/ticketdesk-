# Rapport de tests — TicketDesk 0.2.0

Date : 2026-12-15   Commit testé : c40460d   Environnement : Python 3.13.14, Windows (Git Bash) ; CI : ubuntu-latest, Python 3.13

## Résultats

| Suite             | Tests | Résultat | Durée  |
|-------------------|-------|----------|--------|
| unittest (tests/) | 31    | OK       | 0,56 s |
| smoke.sh          | 1     | OK       | 0,31 s |

## Couverture

Total : 100 % (seuil 90 %). Aucune ligne ni branche non couverte : 78 instructions et 22 branches, toutes exécutées. Le bloc `if __name__ == "__main__":` est exclu volontairement de la mesure ; il est vérifié par le smoke test, qui lance l'application comme en production.

## Mutation

Score : 8/8. Au premier relevé, 6/8 : M1 (titre de 80 caractères refusé) survivait parce que le test utilisait la constante `TITRE_MAX`, modifiée en même temps que le code, et M5 (`en_cours -> ferme` permis) parce que cette transition n'était jamais essayée. Tests ajoutés : `test_limites_litterales_de_la_specification` (valeurs 5, 80, 4 et 81 écrites en dur d'après le README) et `test_table_complete_des_transitions` (4 statuts de départ × 5 arrivées, table écrite en dur).

## Défauts trouvés

| Ticket | Description | Test qui le prouve | Commit de correction |
|--------|-------------|--------------------|----------------------|
| #1042  | `est_en_retard` lisait `.seconds`, qui ignore les jours : un ticket ouvert depuis plus de 24 h n'était jamais en retard | `test_basse_ouvert_depuis_quatre_jours` | a7d7377 (fix: compte les jours dans est_en_retard (#1042)) |
| —      | L'API coupait la connexion sur un `POST` vers une route inconnue sans lire le corps (reset sous Windows) | `test_routes_inconnues` | 87d8756 (fix: lit le corps de la requête avant de répondre 404) |

## Un problème rencontré pendant le TP

Symptôme : `test_routes_inconnues` échouait avec `ConnectionAbortedError: [WinError 10053]` sur le cas `POST /health`.
Cause : `do_POST` répondait 404 sans lire le corps envoyé par le client ; le serveur fermait la connexion avec des octets non lus, ce qui provoquait un reset côté Windows.
Correction : lire le corps (`self.rfile.read(...)`) avant d'envoyer le 404.
Preuve : le test est redevenu vert (28 tests, `app/api.py` à 100 %), puis la CI de la Pull Request est restée verte.

## Limites

Ce que ces tests ne prouvent pas encore : le comportement avec plusieurs clients simultanés, avec des corps très volumineux, le stockage persistant (les tickets sont en mémoire), la sécurité de l'API (aucune authentification) et le fonctionnement dans un conteneur, prévu en séance 04. Une couverture à 100 % ne garantit pas que les tests vérifient les bons comportements, comme l'a montré le ticket #1042.
