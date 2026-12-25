"""Proceso 1.8 Ejecutar en entorno aislado.

Crea un contenedor desechable por cada intento, a través del proxy de
Docker, con estas restricciones:
  * sin red (network_mode none)
  * sistema de archivos de solo lectura; solo /trabajo y /tmp en memoria
  * usuario 20000 sin privilegios, sin capacidades de Linux
  * límite de memoria, CPU, número de procesos y tiempo
El contenedor se borra siempre al terminar, pase lo que pase.
"""
import base64
import json
import logging
import os

import docker
from docker.errors import DockerException
from requests.exceptions import ConnectionError as ErrorConexion, ReadTimeout

from config import CONFIG

log = logging.getLogger("sandbox")
MARCA = "###RESULTADO###"
_RUNNER = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "runner_sandbox.py"),
               encoding="utf-8").read()


class FalloSandbox(RuntimeError):
    """El contenedor no se pudo crear o no devolvió un resultado válido."""


def preparar_carga(caso: dict, codigo: str) -> str:
    carga = {
        "limite": caso["tiempo_limite_seg"],
        "inicio": caso["script_inicio"],
        "remediacion": codigo,
        "entradas": caso["entradas"],
        "salida_esperada": caso["salida_esperada"],
        "sanitizacion": caso["script_sanitizacion"],
        "estado_final": caso["script_estado_final"],
    }
    return base64.b64encode(json.dumps(carga).encode("utf-8")).decode("ascii")


def leer_resultado(registro: str) -> list[dict]:
    """Toma la ÚLTIMA línea marcada: el runner la imprime después de matar al resto."""
    lineas = [l for l in registro.splitlines() if l.startswith(MARCA)]
    if not lineas:
        raise FalloSandbox("El sandbox no devolvió resultado")
    try:
        etapas = json.loads(lineas[-1][len(MARCA):])
    except json.JSONDecodeError as error:
        raise FalloSandbox("El resultado del sandbox no es válido") from error
    if not isinstance(etapas, list):
        raise FalloSandbox("El resultado del sandbox no es válido")
    return etapas


def ejecutar(intento_id: int, caso: dict, codigo: str) -> list[dict]:
    limite_total = caso["tiempo_limite_seg"] * 5 + 15
    cliente = docker.DockerClient(base_url=CONFIG["DOCKER_HOST"], timeout=limite_total + 10)
    contenedor = None
    try:
        contenedor = cliente.containers.create(
            CONFIG["SANDBOX_IMAGE"],
            command=["python3", "-I", "-c", _RUNNER],
            environment={"CARGA": preparar_carga(caso, codigo)},
            user="20000:20000",
            working_dir="/trabajo",
            network_mode="none",
            read_only=True,
            tmpfs={"/trabajo": "rw,exec,nosuid,size=16m,mode=1777",
                   "/tmp": "rw,noexec,nosuid,size=16m,mode=1777"},  # nosec B108: /tmp del sandbox, en memoria
            mem_limit=CONFIG["SANDBOX_MEMORIA"],
            memswap_limit=CONFIG["SANDBOX_MEMORIA"],
            nano_cpus=int(float(CONFIG["SANDBOX_CPUS"]) * 1_000_000_000),
            pids_limit=64,
            cap_drop=["ALL"],
            security_opt=["no-new-privileges:true"],
            labels={"plataforma": "auditoria-stride", "intento": str(intento_id)},
        )
        contenedor.start()
        try:
            contenedor.wait(timeout=limite_total)
        except (ReadTimeout, ErrorConexion):
            log.warning("Intento %s: el contenedor superó el tiempo total", intento_id)
            contenedor.kill()
            return [{"nombre": "contenedor", "ok": False, "tiempo_excedido": True,
                     "codigo": None, "salida": "", "error": "Tiempo total excedido"}]
        registro = contenedor.logs(stdout=True, stderr=False).decode("utf-8", "replace")
        try:
            return leer_resultado(registro)
        except FalloSandbox:
            # Sin resultado: el script agotó la memoria o los procesos y el
            # kernel terminó el contenedor. Cuenta como Auditoría Fallida.
            return [{"nombre": "contenedor", "ok": False, "tiempo_excedido": False,
                     "codigo": None, "salida": "",
                     "error": "El contenedor terminó sin resultado (memoria o procesos agotados)"}]
    except DockerException as error:
        raise FalloSandbox(f"No se pudo usar el sandbox: {error.__class__.__name__}") from error
    finally:
        if contenedor is not None:
            try:
                contenedor.remove(force=True)
            except DockerException:
                log.exception("Intento %s: no se pudo borrar el contenedor", intento_id)
        cliente.close()
