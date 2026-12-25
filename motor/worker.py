"""Worker de auditoría (proceso 1.8 del DFD).

Escucha la cola "auditorias" de Redis. Por cada intento, RQ llama a
auditoria.auditar_intento, que analiza el script y lo ejecuta en el sandbox.
"""
import logging
import os
import sys

from redis import Redis
from rq import Queue, Worker

import auditoria  # noqa: F401 - registra la tarea que encola la API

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
    Worker([cola], connection=conexion).work(with_scheduler=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
