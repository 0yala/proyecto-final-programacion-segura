"""Proceso 1.8.3 Clasificar resultado.

Regla del proyecto: si el script tiene errores, lanza excepciones o se pasa
del tiempo, el intento es una «Auditoría Fallida». Solo se aprueba si todas
las etapas salen bien.
"""
from estatico import reprueba

APROBADA = "aprobada"
FALLIDA = "auditoria_fallida"

_MENSAJES = {
    "inicio": "El escenario del caso no se pudo preparar. Avisa al auditor.",
    "remediacion": "Tu script terminó con un error o lanzó una excepción.",
    "validacion": "El programa no produce la salida esperada después de tu corrección.",
    "sanitizacion": "La vulnerabilidad sigue presente: la prueba de sanitización la explotó.",
    "estado_final": "El estado final del sistema no es el esperado.",
    "contenedor": "Tu script agotó los recursos del contenedor (memoria, procesos o tiempo total).",
}


def clasificar(hallazgos: list[dict], etapas: list[dict]) -> tuple[str, str]:
    if reprueba(hallazgos):
        lineas = sorted({str(h["linea"]) for h in hallazgos if h["severidad"] in ("MEDIUM", "HIGH")})
        return FALLIDA, ("El análisis estático encontró prácticas inseguras en tu script "
                         f"(líneas {', '.join(lineas)}).")
    for etapa in etapas:
        if etapa.get("ok"):
            continue
        nombre = etapa.get("nombre", "contenedor")
        if etapa.get("tiempo_excedido"):
            return FALLIDA, f"Tiempo límite excedido en la etapa «{nombre}»."
        return FALLIDA, _MENSAJES.get(nombre, "La auditoría no se completó.")
    if len(etapas) < 5:
        return FALLIDA, "La auditoría no completó todas las etapas."
    return APROBADA, "Tu script corrigió la vulnerabilidad y pasó todas las pruebas."
