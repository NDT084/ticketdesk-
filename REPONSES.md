# Réponses — TP 3

## 01

Figer `ruff==0.17.6` rend les résultats reproductibles : sur mon poste, sur celui d'un binôme et dans la CI, c'est exactement la même version qui tourne. Avec `ruff>=0.17`, une nouvelle version publiée demain pourrait ajouter ou modifier des règles et faire passer la CI au rouge sans qu'on ait touché au code. On met à jour la version quand on le décide, dans un commit à part.

`.venv/` ne doit jamais être versionné parce qu'il dépend de la machine : il contient des binaires et des chemins absolus propres à mon système (Windows, Linux…), il est lourd, et il se recrée à l'identique avec `python3 -m venv .venv` puis `pip install -r requirements-dev.txt`. Ce qu'on versionne, c'est la recette (`requirements-dev.txt`), pas le résultat.

## A1

Si `est_en_retard` appelait `datetime.now()`, son résultat dépendrait de l'heure à laquelle on lance les tests : un test pourrait passer le matin et échouer le soir, et on ne pourrait pas tester précisément « pile à l'échéance » ou « une seconde après ». En recevant `maintenant` en paramètre, la fonction devient déterministe : les tests fixent une date (`OUVERT = datetime(2026, 12, 15, 10, 0, 0)`) et calculent `maintenant` avec `timedelta`. Les tests sont reproductibles, rapides, et peuvent viser exactement les valeurs limites.

## A2

Renvoyer une copie évite les effets de bord : l'appelant garde son ticket d'origine intact, même si le même objet est utilisé ailleurs (par exemple dans la liste `TICKETS` de l'API). Le code est plus prévisible et plus facile à tester. Le test `test_ticket_original_inchange` le vérifie : après `changer_statut(self.ticket, "en_cours")`, `self.ticket["statut"]` vaut toujours `"ouvert"`.

## A3

Non : `127.0.0.1` est l'adresse de boucle locale, l'API n'écoute que sur la machine elle-même. Une autre machine du labo ne peut pas la joindre. C'est prudent parce que l'API n'a aucune authentification et stocke les tickets en mémoire : on évite de l'exposer au réseau par erreur. En séance 04, dans un conteneur, `127.0.0.1` désignera le conteneur lui-même : même avec le port publié, l'hôte ne pourra pas l'atteindre. Il faudra écouter sur `0.0.0.0` (toutes les interfaces du conteneur) et contrôler l'exposition avec la publication de port.

## B1

Classes d'équivalence de `valider_titre` :

- titre valide (5 à 80 caractères après nettoyage), avec ou sans espaces en trop ;
- titre trop court (moins de 5 caractères, y compris la chaîne vide et un titre qui ne devient court qu'après nettoyage, comme `"  HS!  "`) ;
- titre trop long (plus de 80 caractères) ;
- valeur qui n'est pas une chaîne (`None`, `42`, une liste) : `TypeError`.

Valeurs limites testées : 0, 4 et 5 pour le minimum, 80 et 81 pour le maximum.

On teste 4 et 5 parce qu'une erreur classique est de se tromper d'opérateur (`<` au lieu de `<=`) : avec seulement 5, on vérifie que la limite est acceptée, mais pas que la valeur juste en dessous est refusée. Les deux ensemble prouvent que la frontière est exactement au bon endroit.

## B2

En remplaçant `TITRE_MIN - 1` par `TITRE_MIN` dans la boucle, j'obtiens :

```
FAIL: test_longueurs_limites_refusees (...) (longueur=5)
AssertionError: ValueError not raised
```

`subTest` affiche la valeur qui a échoué (`longueur=5`) et continue avec les autres cas. Avec une simple boucle, le test s'arrêterait au premier échec sans dire quelle valeur était en cause, et les cas suivants ne seraient pas exécutés.

## B3

`setUp` est appelé avant chaque test : il crée un ticket neuf (`creer_ticket("Imprimante HS", " Haute ")`) pour chacun. Chaque test part donc d'un état connu et ne dépend pas des autres. Si l'objet était partagé et qu'un test le modifiait (par exemple en changeant son statut), les tests suivants verraient un ticket déjà modifié : leurs résultats dépendraient de l'ordre d'exécution, avec des échecs difficiles à comprendre.

## C1

Non, ce n'est plus un test unitaire : `test_api.py` démarre un vrai serveur HTTP et envoie de vraies requêtes, il vérifie que le serveur, le routage, le JSON et les règles métier fonctionnent ensemble. C'est un test d'intégration.

Dans la pyramide des tests :

- en bas, `test_regles.py` : tests unitaires, nombreux et très rapides ;
- au milieu, `test_api.py` : tests d'intégration, moins nombreux ;
- en haut, `smoke.sh` : un seul test de bout en bout, qui lance l'application comme en production et vérifie qu'elle répond.

## C2

Le port 0 demande au système de choisir un port libre. Le test ne dépend pas d'un port fixe comme 8000, qui pourrait déjà être occupé (une API lancée à la main, un autre test, la CI) ; on lit ensuite le vrai port dans `server_address[1]`.

`api.TICKETS` est une liste globale en mémoire, partagée par tout le serveur. La vider dans `setUp` fait partir chaque test d'un stockage vide : sinon `test_creer_puis_lister` trouverait les tickets créés par d'autres tests, et l'identifiant ou le nombre de tickets dépendrait de l'ordre des tests.

## C3

Si `curl` échoue à chaque essai, le script sort par `exit 1` (ou plus tôt, sur une erreur, à cause de `set -euo pipefail`). Sans `trap … EXIT`, le serveur lancé en arrière-plan avec `&` continuerait de tourner : il occuperait le port 8000 et ferait échouer le prochain lancement, en local comme dans la CI. Le `trap` garantit qu'on arrête l'API à la sortie, quelle que soit la raison.

Vérifier le contenu permet de détecter une API qui répond 200 mais n'est pas en bon état : c'est exactement ce que montre l'échec provoqué en remplaçant `"ok"` par `"degrade"`. Le code HTTP dit seulement que le serveur a répondu, le contenu dit qu'il est en bonne santé.

## D1

Au premier rapport (commit `0b389ce`), le total est de 77 %. Il manque :

- `app/api.py`, ligne 30 : le `404 {"erreur": "Route inconnue"}` sur un `GET` vers une route inconnue ;
- `app/api.py`, lignes 34-35 : le `404` sur un `POST` vers une autre route que `/tickets` ;
- `app/api.py`, ligne 40 : le `400` quand le corps est un JSON valide mais pas un objet (par exemple `[1, 2]`) ;
- `app/stats.py`, lignes 1 à 16 : le module entier, jamais importé par les tests.

Les tests `test_routes_inconnues` et `test_corps_invalide` couvrent les lignes de l'API, et `tests/test_stats.py` couvre `app/stats.py`.

## D2

Parce qu'aucun test n'importait ni n'appelait `app/stats.py`. Un test ne peut pas échouer sur du code qu'il n'exécute pas : « aucun échec » ne veut pas dire « code vérifié ». Le module est quand même compté (0 %) parce que `pyproject.toml` déclare `source = ["app"]`, ce qui oblige coverage à mesurer tout le paquet, y compris les fichiers jamais chargés.

## D3

Ce n'est pas tricher. Ce bloc ne contient que le démarrage du serveur en production (lire le port, `serve_forever`, gérer Ctrl+C) : il ne contient aucune règle métier, et les tests ne doivent pas le lancer, puisqu'ils créent eux-mêmes le serveur avec `creer_serveur(0, …)`. L'exclusion est explicite et visible dans `pyproject.toml`, ce n'est pas une ligne cachée.

Il est malgré tout vérifié par le smoke test : `scripts/smoke.sh` lance `python3 -m app.api`, donc exactement ce bloc, et vérifie que `/health` répond `"ok"`, en local comme dans la CI.

## E1

Ruff signalait 9 problèmes dans la première version de `app/stats.py`. Trois d'entre eux :

- **B006** (argument par défaut mutable, `statuts=[]`) : la liste est créée une seule fois, à la définition de la fonction, et partagée entre tous les appels. Si la fonction la modifiait, la modification resterait d'un appel à l'autre. Ici le paramètre n'était utilisé nulle part : je l'ai supprimé après avoir vérifié avec `grep` qu'aucun appelant ne s'en servait.
- **E722** (`except:` nu) : il attrape toutes les exceptions, y compris des erreurs sans rapport (une faute de frappe, un `KeyboardInterrupt`), et les masque. Le code ne prévoyait que la clé absente ; je l'ai remplacé par `compte.get(statut, 0) + 1`, sans `try`.
- **F401 / F841** (imports `os`, `json`, `datetime` inutilisés, variable `total` jamais utilisée) : du code mort qui trompe le lecteur, qui croit qu'il sert à quelque chose. Pour F841, la correction proposée par Ruff gardait `len(tickets)` seul sur sa ligne ; la bonne correction supprime la ligne.

On peut aussi citer **E711** (`== None` au lieu de `is None`) : `==` peut être redéfini par un objet, alors que `is` compare l'identité et ne se trompe pas.

## E2

Les tests de `tests/test_stats.py` servent de filet de sécurité : ils fixent le comportement attendu (liste vide, comptage, ticket sans statut ignoré) avant toute modification. Après le nettoyage, s'ils restent verts, on sait que le refactoring n'a rien cassé. Sans eux, `app/stats.py` était à 0 % de couverture : on aurait pu changer son comportement sans s'en apercevoir.

## E3

Un fichier mal formaté fait échouer `ruff format --check .` dans l'étape « Lint et formatage » : la commande renvoie un code différent de 0, le job `tests` passe au rouge et la PR affiche une croix rouge. Un `except:` nu fait échouer `ruff check` avec la règle E722 ; grâce à `--output-format=github`, l'erreur s'affiche directement sur la ligne concernée dans la PR. Dans les deux cas, les étapes suivantes (tests, smoke test) ne sont pas lancées, et une fois `main` protégée, la PR ne peut pas être fusionnée.

## F1

Les étapes qui ont tourné sur la PR : préparation du job, `actions/checkout`, `actions/setup-python`, « Installer les outils de qualité », « Analyser les scripts Bash », « Contrôle de santé du runner », « Lint et formatage », « Tests et couverture », « Smoke test de l'API », puis le nettoyage. La plus longue est « Installer les outils de qualité » (environ 3 à 4 secondes, le temps de télécharger Ruff et coverage) ; les tests et la couverture prennent 1 à 2 secondes.

La CI se déclenche sur la PR grâce au déclencheur `pull_request:` du workflow, qui n'a pas de filtre de branche : il s'applique à toute PR. Le filtre `branches: [main]` ne concerne que `push`, ce qui évite de lancer la CI deux fois sur chaque commit de la branche de travail.

## F2

Ouvrir la PR tôt permet que la CI tourne sur chaque push et signale un problème dès qu'il apparaît, plutôt qu'à la fin. Le relecteur voit le travail avancer et peut réagir avant que tout soit fini, ce qui évite de tout refaire. C'est aussi grâce à la PR ouverte qu'on voit, à la partie G, l'historique des checks passer au rouge avec le test de régression puis au vert avec la correction.

## G1

Dans l'interpréteur, pour le ticket #1042 (ouvert le 7 décembre à 9 h, vérifié le 11 décembre à 9 h) :

```
>>> ecoule
datetime.timedelta(days=4)
>>> ecoule.days, ecoule.seconds, ecoule.total_seconds()
(4, 0, 345600.0)
```

Un `timedelta` est stocké en jours, secondes et microsecondes. L'attribut `.seconds` ne contient que les secondes restantes après les jours entiers (entre 0 et 86 399), pas la durée totale. L'ancien code comparait `ecoule.seconds > DELAIS_HEURES[niveau] * 3600`, soit ici `0 > 259200` : faux. Le ticket n'était donc jamais en retard, alors que 96 h dépassent largement les 72 h. La durée totale est donnée par `.total_seconds()`.

## G2

Tous les tests de la partie B utilisaient des durées de moins de 24 h (le ticket critique de 2 h : 1 h 59, 2 h, 2 h 1 s). Pour une durée de moins d'un jour, `.days` vaut 0 et `.seconds` est égal à la durée totale : le bug est invisible. La couverture était à 100 % parce que chaque ligne était exécutée, mais aucune valeur ne déclenchait l'erreur. Il manquait la classe d'équivalence « durée écoulée de plus d'un jour », c'est-à-dire en pratique les priorités basse (72 h) et normale (24 h).

## G3

`ecoule.days * 86400 + ecoule.seconds` donne le bon résultat dans ce cas, mais ce n'est pas la meilleure correction : on refait à la main un calcul que `timedelta` sait faire, on oublie les microsecondes, et on garde des nombres magiques (`86400`, `3600`) faciles à mal recopier. Comparer directement deux durées, `maintenant - ouvert_le > timedelta(hours=DELAIS_HEURES[niveau])`, est plus court, plus lisible et exact.

Il ne faut surtout pas modifier la valeur attendue du test : le test traduit la spécification (« en retard strictement après l'échéance », délai de 72 h). Le changer pour qu'il passe reviendrait à valider le bug et à le protéger, alors que c'est le code qui est faux.

## H1

Contre ma suite avant amélioration (commit `a7d7377`), deux mutants survivaient : 6/8.

- **M1** (titre de 80 caractères refusé) survivait parce que mes tests utilisaient la constante `TITRE_MAX` importée du code. Le mutant remplace `TITRE_MAX = 80` par `79` : le test testait alors 79 et 80 au lieu de 80 et 81, et passait toujours. Le test suivait le code au lieu de suivre la spécification.
- **M5** (`en_cours -> ferme` permis) survivait parce que cette transition n'était jamais essayée.

J'ai ajouté `test_limites_litterales_de_la_specification` (5, 80, 4 et 81 écrits en dur d'après le README) et `test_table_complete_des_transitions` (4 statuts de départ × 5 arrivées, dont un statut inconnu). Le score est passé à 8/8.

## H2

Non. Les 9 tests proposés par l'IA (Gemini) passent et respectent la spécification ; je l'ai vérifié en comparant chacun au tableau des règles du README, comme noté dans `IA.md`. Le problème n'était pas un test faux mais des tests manquants.

## H3

Score de mutation : IA 5/8, ma suite avant 6/8, ma suite après 8/8.

L'IA a laissé survivre M5 (transition `en_cours -> ferme` jamais essayée), M7 (casse de la priorité : `niveau_priorite` et `creer_ticket` ne sont pas testés) et M8 (retour du bug #1042 : elle n'a testé que le niveau critique de 2 h, aucune durée de plus d'un jour). Il lui manquait la spécification : elle n'avait que le code, donc elle a testé ce que le code fait, pas ce qu'il doit faire, et elle ne connaissait ni le ticket #1042 ni la règle sur la casse.

## I1

À compléter après la revue du binôme : citer un commentaire reçu, ce que j'en ai fait (nouveau commit ou explication), et si un commentaire m'a fait changer d'avis.

## I2

« Create a merge commit » garde tous les commits de la branche et ajoute un commit de fusion. L'historique conserve donc la preuve demandée à la partie G : le commit du test rouge (`test: reproduit le ticket #1042`) puis celui de la correction (`fix: compte les jours dans est_en_retard (#1042)`). Les identifiants de commit cités dans `RAPPORT_TESTS.md` restent valables sur `main`. « Squash and merge » écraserait tous les commits de la branche en un seul : on perdrait cette histoire et ces identifiants.

Après la fusion, `git log --graph` montre deux lignes : `main` d'un côté, la branche `feature/qualite-tests` avec ses commits de l'autre, qui se rejoignent au commit de fusion, sur lequel on pose le tag `v0.2.0`.
