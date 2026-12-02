#!/usr/bin/env bash
# Construye y levanta todos los servicios. Se usa dentro de la VM:
#   cd /vagrant && ./scripts/levantar.sh
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -f .env ]; then
  echo "No existe el archivo .env. Ejecuta 'vagrant provision' desde tu equipo para generarlo." >&2
  exit 1
fi

docker compose --profile herramientas build sandbox
docker compose up -d --build --remove-orphans
docker compose ps
