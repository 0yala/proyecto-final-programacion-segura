#!/usr/bin/env bash
# Detiene los servicios sin borrar los datos. Se usa dentro de la VM:
#   cd /vagrant && ./scripts/detener.sh
set -euo pipefail
cd "$(dirname "$0")/.."

docker compose down
