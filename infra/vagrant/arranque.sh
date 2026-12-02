#!/usr/bin/env bash
# Arranque de la plataforma (se ejecuta en cada "vagrant up", como root).
#  1. Crea el archivo .env con claves aleatorias si no existe.
#  2. Crea el certificado TLS autofirmado si no existe.
#  3. Construye la imagen del sandbox y levanta los contenedores.
set -euo pipefail

PROYECTO=/vagrant
CERTS=/opt/auditoria/certs
cd "$PROYECTO"

# 1. Variables de entorno y secretos
if [ ! -f .env ]; then
  echo "[arranque] Generando .env con claves aleatorias"
  # tr elimina los \r por si el archivo llegó con finales de línea de Windows.
  tr -d '\r' < .env.example | awk -F= '
    /^[A-Z_]+=__GENERAR__$/ {
      cmd = "openssl rand -hex 32"
      cmd | getline clave
      close(cmd)
      print $1 "=" clave
      next
    }
    { print }
  ' > .env
  chmod 600 .env
else
  echo "[arranque] Se conserva el .env existente"
fi

# 2. Certificado TLS autofirmado para https://localhost
if [ ! -f "${CERTS}/servidor.crt" ]; then
  echo "[arranque] Generando certificado TLS autofirmado"
  install -d -m 0750 "$CERTS"
  openssl req -x509 -nodes -newkey rsa:2048 -days 365 \
    -keyout "${CERTS}/servidor.key" -out "${CERTS}/servidor.crt" \
    -subj "/CN=localhost/O=Equipo 2 Programacion Segura" \
    -addext "subjectAltName=DNS:localhost,IP:127.0.0.1" 2> /dev/null
  # Nginx corre con el usuario 101 dentro del contenedor.
  chown 101:101 "$CERTS" "${CERTS}/servidor.key" "${CERTS}/servidor.crt"
  chmod 600 "${CERTS}/servidor.key"
  chmod 644 "${CERTS}/servidor.crt"
fi

# 3. Imágenes y contenedores
echo "[arranque] Construyendo la imagen del sandbox"
docker compose --profile herramientas build sandbox

echo "[arranque] Levantando la plataforma"
docker compose up -d --build --remove-orphans

docker compose ps
puerto="${VM_PUERTO:-8443}"
echo
echo "[arranque] Plataforma lista en https://localhost:${puerto}"
echo "[arranque] Para revisar el estado: vagrant ssh -c 'cd /vagrant && ./scripts/estado.sh'"
