"""Tarea que ejecuta el worker por cada intento (proceso 1.8 del DFD).

Pasos:
  1. Marca el intento como "ejecutando".
  2. Analiza el script con Bandit (1.7). Si hay hallazgos medios o altos,
     el intento queda como Auditoría Fallida sin ejecutarse.
  3. Ejecuta las etapas en el sandbox (1.8.1 y 1.8.2).
  4. Clasifica el resultado (1.8.3) y lo guarda en la base de datos.
"""
import json
import logging
import os
import re
import time

from sqlalchemy import create_engine, text

import estatico
import sandbox
from clasificacion import FALLIDA, clasificar
from config import CONFIG

log = logging.getLogger("auditoria")
_NOMBRE_SEGURO = re.compile(r"^[0-9a-f]{32}\.py$")
_motor = None


def _bd():
    global _motor
    if _motor is None:
        _motor = create_engine(CONFIG["DATABASE_URL"], pool_pre_ping=True, pool_size=2)
    return _motor


def auditar_intento(intento_id: int) -> str:
    inicio = time.monotonic()
    with _bd().begin() as c:
        fila = c.execute(text(
            "UPDATE intentos SET estado = 'ejecutando', actualizado_en = now() "
            "WHERE id = :id AND estado = 'en_cola' RETURNING caso_id, archivo_script"),
            {"id": intento_id}).mappings().first()
        if fila is None:
            log.info("Intento %s ya no está en cola", intento_id)
            return "omitido"
        caso = c.execute(text(
            "SELECT script_inicio, entradas, salida_esperada, script_sanitizacion, "
            "script_estado_final, tiempo_limite_seg FROM casos WHERE id = :id"),
            {"id": fila["caso_id"]}).mappings().first()

    hallazgos, etapas = [], []
    try:
        ruta = _ruta_segura(fila["archivo_script"])
        hallazgos = estatico.analizar(ruta)
        if estatico.reprueba(hallazgos):
            etapas = [{"nombre": "analisis_estatico", "ok": False}]
        else:
            with open(ruta, encoding="utf-8") as origen:
                codigo = origen.read()
            etapas = sandbox.ejecutar(intento_id, dict(caso), codigo)
        estado, motivo = clasificar(hallazgos, etapas)
    except (sandbox.FalloSandbox, RuntimeError, OSError, ValueError) as error:
        log.exception("Intento %s: falla de la plataforma", intento_id)
        estado, motivo = FALLIDA, f"La plataforma no pudo completar la auditoría ({error})."

    _guardar(intento_id, estado, motivo, hallazgos, etapas, int((time.monotonic() - inicio) * 1000))
    log.info("Intento %s: %s", intento_id, estado)
    return estado


def _ruta_segura(nombre: str) -> str:
    # El nombre lo generó la API, pero se revisa otra vez para impedir rutas como "../".
    if not _NOMBRE_SEGURO.match(nombre or ""):
        raise ValueError("nombre de archivo no válido")
    return os.path.join(CONFIG["UPLOAD_DIR"], nombre)


def _guardar(intento_id, estado, motivo, hallazgos, etapas, duracion) -> None:
    validacion = next((e for e in etapas if e.get("nombre") == "validacion"), {})
    remediacion = next((e for e in etapas if e.get("nombre") == "remediacion"), {})
    with _bd().begin() as c:
        c.execute(text(
            "UPDATE intentos SET estado = :e, motivo = :m, hallazgos_bandit = CAST(:h AS JSONB), "
            "resultado_etapas = CAST(:r AS JSONB), salida = :s, codigo_salida = :cs, "
            "duracion_ms = :d, actualizado_en = now() WHERE id = :id"),
            {"e": estado, "m": motivo, "h": json.dumps(hallazgos, ensure_ascii=False),
             "r": json.dumps(etapas, ensure_ascii=False), "s": validacion.get("salida"),
             "cs": remediacion.get("codigo"), "d": duracion, "id": intento_id})
        c.execute(text("INSERT INTO bitacora (evento, detalle) VALUES ('intento_evaluado', "
                       "CAST(:d AS JSONB))"),
                  {"d": json.dumps({"intento_id": intento_id, "estado": estado})})
