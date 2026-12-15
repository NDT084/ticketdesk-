#!/usr/bin/env bash
# smoke.sh — démarre l'API, vérifie /health, puis l'arrête.
# Usage : ./scripts/smoke.sh
# Code de sortie : 0 si l'API répond « ok », 1 sinon.

set -euo pipefail

PORT="${TICKETDESK_PORT:-8000}"
URL="http://127.0.0.1:${PORT}/health"

TICKETDESK_PORT="$PORT" python3 -m app.api &
PID_API=$!
trap 'kill "$PID_API" 2> /dev/null || true' EXIT

# L'API met un instant à démarrer : jusqu'à 20 essais, toutes les 0,5 s
for _ in $(seq 1 20); do
  if reponse=$(curl --silent --fail --noproxy '*' "$URL"); then
    echo "Réponse : $reponse"
    if [[ "$reponse" == *'"statut": "ok"'* ]]; then
      echo "Smoke test : OK"
      exit 0
    fi
    break
  fi
  sleep 0.5
done

echo "Smoke test : ÉCHEC, pas de réponse « ok » sur $URL" >&2
exit 1
