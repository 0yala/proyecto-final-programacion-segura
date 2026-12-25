"""Proceso 1.7 Validar sanitización: análisis estático con Bandit.

Bandit solo lee el código y revisa su árbol de sintaxis; nunca lo ejecuta.
Se analiza únicamente el script del analista, porque el script inicial del
caso es vulnerable a propósito. Cuentan los hallazgos de severidad media y
alta; los de severidad baja se reportan pero no reprueban.
"""
import json
import subprocess  # nosec B404: se usa con argumentos fijos, sin terminal
import sys

SEVERIDADES_QUE_REPRUEBAN = {"MEDIUM", "HIGH"}


def analizar(ruta: str, limite_seg: int = 30) -> list[dict]:
    proceso = subprocess.run([sys.executable, "-m", "bandit", "-q", "-f", "json", ruta],  # nosec B603
                             capture_output=True, text=True, timeout=limite_seg)
    # Bandit sale con 1 cuando hay hallazgos; solo otros códigos son error.
    if proceso.returncode not in (0, 1):
        raise RuntimeError("Bandit no pudo analizar el script")
    return resumir(json.loads(proceso.stdout or "{}"))


def resumir(reporte: dict) -> list[dict]:
    return [{
        "prueba": r.get("test_id"),
        "nombre": r.get("test_name"),
        "severidad": r.get("issue_severity"),
        "confianza": r.get("issue_confidence"),
        "linea": r.get("line_number"),
        "mensaje": r.get("issue_text"),
    } for r in reporte.get("results", [])]


def reprueba(hallazgos: list[dict]) -> bool:
    return any(h["severidad"] in SEVERIDADES_QUE_REPRUEBAN for h in hallazgos)
