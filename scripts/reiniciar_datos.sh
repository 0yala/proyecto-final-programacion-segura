#!/usr/bin/env bash
# Borra la base de datos, la cola y los archivos subidos, y vuelve a
# levantar todo desde cero. Sirve cuando cambia el esquema de la base.
set -euo pipefail
cd "$(dirname "$0")/.."

read -r -p "Esto borra todos los datos de la plataforma. Escribe BORRAR para continuar: " respuesta
if [ "$respuesta" != "BORRAR" ]; then
  echo "Cancelado."
  exit 0
fi

docker compose down --volumes
./scripts/levantar.sh
