#!/usr/bin/env bash
# healthcheck.sh — vérifie qu'un poste est prêt pour TicketDesk.
# Usage : ./scripts/healthcheck.sh
# Code de sortie : 0 si tous les contrôles passent, 1 sinon.

set -euo pipefail

DISQUE_MIN_MO="${DISQUE_MIN_MO:-500}"
ECHECS=0

ok()    { printf '  [OK]    %s\n' "$1"; }
avert() { printf '  [AVERT] %s\n' "$1"; }
ko()    { printf '  [KO]    %s\n' "$1" >&2; ECHECS=$((ECHECS + 1)); }

verifier_commande() {
  if command -v "$1" > /dev/null 2>&1; then
    ok "$1 est installé"
  else
    ko "$1 est introuvable dans le PATH"
  fi
}

echo "== TicketDesk · contrôle de santé de $(hostname) =="

# 1. Outils indispensables
verifier_commande git
verifier_commande python3

# 2. Version de Python : 3.10 minimum
if command -v python3 > /dev/null 2>&1; then
  version=$(python3 -V 2>&1 | cut -d' ' -f2)
  if python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then
    ok "Python $version (3.10 minimum)"
  else
    ko "Python $version : il faut la version 3.10 ou plus"
  fi
fi

# 3. Espace disque disponible dans le dossier courant
libre_mo=$(df -Pm . | awk 'NR == 2 { print $4 }')
if (( libre_mo >= DISQUE_MIN_MO )); then
  ok "Disque : ${libre_mo} Mo libres (minimum ${DISQUE_MIN_MO})"
else
  ko "Disque : ${libre_mo} Mo libres, il en faut ${DISQUE_MIN_MO}"
fi

# 4. Configuration par variable d'environnement
if [[ -n "${TICKETDESK_ENV:-}" ]]; then
  ok "TICKETDESK_ENV=${TICKETDESK_ENV}"
else
  ko "TICKETDESK_ENV n'est pas définie (voir .env.example)"
fi

# 5. Résolution DNS, nécessaire pour git push
if python3 -c 'import socket; socket.gethostbyname("github.com")' 2> /dev/null; then
  ok "DNS : github.com est résolu"
else
  ko "DNS : impossible de résoudre github.com"
fi

# 6. Clé SSH : recommandée, pas obligatoire
if [[ -f "$HOME/.ssh/id_ed25519.pub" ]]; then
  ok "Clé SSH ed25519 présente"
else
  avert "Pas de clé SSH ed25519 (facultatif si vous poussez en HTTPS)"
fi

echo "----"
if (( ECHECS == 0 )); then
  echo "Résultat : poste prêt."
  exit 0
fi
echo "Résultat : ${ECHECS} contrôle(s) en échec." >&2
exit 1