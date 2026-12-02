#!/usr/bin/env bash
# Muestra los registros de un servicio (o de todos si no indicas ninguno).
#   ./scripts/logs.sh          todos los servicios
#   ./scripts/logs.sh api      solo la API
set -euo pipefail
cd "$(dirname "$0")/.."

docker compose logs --tail=100 --follow "$@"
