#!/usr/bin/env bash
# Aprovisionamiento base de la VM (se ejecuta una sola vez, como root).
# Instala Docker Engine desde el repositorio oficial y aplica la
# configuración endurecida del daemon.
set -euo pipefail

export DEBIAN_FRONTEND=noninteractive
PROYECTO=/vagrant

echo "[base] Actualizando paquetes del sistema"
apt-get update -qq
apt-get install -y -qq ca-certificates curl openssl > /dev/null

if ! command -v docker > /dev/null 2>&1; then
  echo "[base] Instalando Docker Engine"
  install -m 0755 -d /etc/apt/keyrings
  curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
  chmod a+r /etc/apt/keyrings/docker.asc

  arquitectura="$(dpkg --print-architecture)"
  # shellcheck source=/dev/null
  version="$(. /etc/os-release && echo "$VERSION_CODENAME")"
  echo "deb [arch=${arquitectura} signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian ${version} stable" \
    > /etc/apt/sources.list.d/docker.list

  apt-get update -qq
  apt-get install -y -qq docker-ce docker-ce-cli containerd.io \
    docker-buildx-plugin docker-compose-plugin > /dev/null
else
  echo "[base] Docker ya estaba instalado"
fi

echo "[base] Aplicando configuración del daemon de Docker"
install -m 0644 "${PROYECTO}/infra/docker/daemon.json" /etc/docker/daemon.json
systemctl enable docker > /dev/null 2>&1
systemctl restart docker

# El usuario vagrant puede usar docker sin sudo dentro de la VM.
usermod -aG docker vagrant

# Carpeta para los certificados TLS, fuera de la carpeta compartida.
install -d -m 0750 /opt/auditoria/certs

echo "[base] Listo: $(docker --version)"
