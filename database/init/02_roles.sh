#!/usr/bin/env bash
# Crea los roles de aplicación con el mínimo privilegio necesario.
# PostgreSQL ejecuta este script una sola vez, después de 01_esquema.sql.
#
#   rol_api     lo usa la API: lee y escribe usuarios, casos e intentos.
#   rol_worker  lo usa el worker: lee casos y actualiza intentos.
#
# Ninguno de los dos puede borrar registros de la bitácora ni modificarlos.
# Las contraseñas llegan por variables de entorno y psql las inserta como
# literales (:'variable'), así que no hay riesgo de inyección.
set -euo pipefail

psql -v ON_ERROR_STOP=1 \
     --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
     -v clave_api="$DB_API_PASSWORD" \
     -v clave_worker="$DB_WORKER_PASSWORD" <<'SQL'
CREATE ROLE rol_api    LOGIN PASSWORD :'clave_api';
CREATE ROLE rol_worker LOGIN PASSWORD :'clave_worker';

REVOKE ALL ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO rol_api, rol_worker;

-- API
GRANT SELECT, INSERT, UPDATE ON usuarios, casos, intentos TO rol_api;
GRANT SELECT, INSERT         ON bitacora                  TO rol_api;
GRANT USAGE ON SEQUENCE usuarios_id_seq, casos_id_seq,
                        intentos_id_seq, bitacora_id_seq  TO rol_api;

-- Worker
GRANT SELECT          ON casos     TO rol_worker;
GRANT SELECT, UPDATE  ON intentos  TO rol_worker;
GRANT INSERT          ON bitacora  TO rol_worker;
GRANT USAGE ON SEQUENCE bitacora_id_seq TO rol_worker;
SQL

echo "Roles rol_api y rol_worker creados"
