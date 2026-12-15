#TicketDesk

API de gestion de tickets techniques (projets pédagogique, données fictives) 

## Lancer les tests

    python -m unittest discorver -s tests -v

## Lancer l'API

```bash
python3 -m app.api   # http://127.0.0.1:8000/health
```

## Règles métier (spécification)

| Règle      | Détail                                                         |
|------------|----------------------------------------------------------------|
| Titre      | 5 à 80 caractères, comptés après suppression des espaces en trop |
| Priorités  | basse (1), normale (2), haute (3), critique (4) ; casse ignorée |
| Délai      | basse 72 h · normale 24 h · haute 8 h · critique 2 h           |
| Retard     | en retard **strictement après** l'échéance                     |
| Statuts    | ouvert → en_cours, ferme · en_cours → ouvert, resolu ·         |
|            | resolu → en_cours, ferme · ferme : définitif                   |

## API

| Méthode | Route    | Réponse                                             |
|---------|----------|-----------------------------------------------------|
| GET     | /health  | 200 {"statut": "ok", "version": "…"}                |
| GET     | /tickets | 200 et la liste des tickets                         |
| POST    | /tickets | 201 et le ticket créé · 400 si le corps est invalide |
| autre   | …        | 404 {"erreur": "Route inconnue"}                    |
