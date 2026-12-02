#!/usr/bin/env bash
# Revisa que la plataforma esté funcionando y deja el resultado en
# evidencias/estado.txt. Se usa dentro de la VM:
#   cd /vagrant && ./scripts/estado.sh
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1

mkdir -p evidencias
salida="evidencias/estado.txt"
fallas=0

revisar() {
  local nombre="$1"; shift
  if "$@" > /dev/null 2>&1; then
    printf '  [OK]    %s\n' "$nombre"
  else
    printf '  [FALLA] %s\n' "$nombre"
    fallas=$((fallas + 1))
  fi
}

servicio_sano() {
  local estado
  estado="$(docker compose ps --format '{{.Health}}' "$1" 2> /dev/null)"
  [ "$estado" = "healthy" ]
}

servicio_activo() {
  local estado
  estado="$(docker compose ps --format '{{.State}}' "$1" 2> /dev/null)"
  [ "$estado" = "running" ]
}

{
  echo "Estado de la plataforma - $(date '+%Y-%m-%d %H:%M:%S')"
  echo
  echo "Servicios:"
  revisar "nginx en ejecución"        servicio_activo nginx
  revisar "portal responde (salud)"   servicio_sano portal
  revisar "api responde (salud)"      servicio_sano api
  revisar "worker conectado a Redis"  servicio_sano worker
  revisar "postgres acepta conexiones" servicio_sano postgres
  revisar "redis responde"            servicio_sano redis
  revisar "proxy de Docker activo"    servicio_activo proxy-docker
  echo
  echo "Seguridad:"
  revisar "HTTPS responde en el puerto 443" \
    curl -sk --max-time 5 -o /dev/null https://localhost/salud
  revisar "HTTP sin cifrar no está publicado" \
    bash -c '! curl -s --max-time 3 -o /dev/null http://localhost:80/'
  revisar "cabecera Content-Security-Policy presente" \
    bash -c 'curl -skI --max-time 5 https://localhost/salud | grep -qi "^content-security-policy"'
  revisar "Nginx no revela su versión" \
    bash -c '! curl -skI --max-time 5 https://localhost/salud | grep -qi "^server: nginx/"'
  revisar "imagen del sandbox construida" \
    docker image inspect "$(grep -E '^SANDBOX_IMAGE=' .env | cut -d= -f2)"
  echo
  if [ "$fallas" -eq 0 ]; then
    echo "Resultado: todo en orden"
  else
    echo "Resultado: ${fallas} revisión(es) con falla. Usa ./scripts/logs.sh <servicio> para ver el detalle."
  fi
} | tee "$salida"

echo
echo "Resultado guardado en ${salida}"
