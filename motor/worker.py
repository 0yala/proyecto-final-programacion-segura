"""Worker de auditoría (proceso 3.6 del DFD).

Escucha la cola "auditorias" de Redis. Por ahora solo se conecta y espera
trabajos. La lógica de cada intento (ejecutar en el sandbox, comparar la
salida, marcar «Auditoría Fallida» y registrar el resultado) se agrega en
el módulo auditoria.py.
"""
import logging
import os
import sys

from redis import Redis
from rq import Queue, Worker

NOMBRE_COLA = "auditorias"

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("worker")


def main() -> int:
    url = os.environ.get("REDIS_URL", "").strip()
    if not url:
        log.error("Falta la variable de entorno REDIS_URL")
        return 1

    conexion = Redis.from_url(url)
    conexion.ping()
    log.info("Conectado a Redis, escuchando la cola '%s'", NOMBRE_COLA)

    cola = Queue(NOMBRE_COLA, connection=conexion)
    Worker([cola], connection=conexion).work()
    return 0


if __name__ == "__main__":
    sys.exit(main())
