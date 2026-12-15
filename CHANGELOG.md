# Journal des modifications

Les évolutions notables de TicketDesk sont consignées ici.
Format : [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/) · versions : [SemVer](https://semver.org/lang/fr/).

## [Non publié]

## [0.2.0] — 2026-12-15

### Ajouté
- Règles métier : validation du titre, statuts, délais de résolution (SLA)
- API HTTP minimale : `/health`, `/tickets`
- Tests unitaires, tests de l'API, smoke test et mesure de couverture
- Ruff, couverture et smoke test dans la CI ; modèle de Pull Request

### Corrigé
- `est_en_retard` ignorait les jours écoulés (#1042)
- L'API lisait mal le corps d'une requête sur une route inconnue (reset de connexion sous Windows)

## [0.1.0] — 2026-12-01

### Ajouté
- Priorités des tickets, tests et CI
- Script `healthcheck.sh`
