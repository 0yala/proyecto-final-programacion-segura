"""Configuración de la API leída de variables de entorno.

Si falta una variable obligatoria la aplicación no arranca. Así un error de
configuración se detecta al levantar el contenedor y no a mitad de una
petición.
"""
import os


class ErrorConfiguracion(RuntimeError):
    """Falta una variable de entorno obligatoria."""


def _obligatoria(nombre: str) -> str:
    valor = os.environ.get(nombre, "").strip()
    if not valor:
        raise ErrorConfiguracion(f"Falta la variable de entorno {nombre}")
    return valor


def cargar_configuracion() -> dict:
    return {
        "SECRET_KEY": _obligatoria("API_SECRET_KEY"),
        "JWT_SECRET": _obligatoria("JWT_SECRET"),
        "JWT_MINUTOS": int(os.environ.get("JWT_MINUTOS", "30")),
        "DATABASE_URL": _obligatoria("DATABASE_URL"),
        "REDIS_URL": _obligatoria("REDIS_URL"),
        "UPLOAD_DIR": os.environ.get("UPLOAD_DIR", "/datos/archivos"),
        # Flask rechaza con 413 cualquier petición más grande que esto.
        "MAX_CONTENT_LENGTH": 2 * 1024 * 1024,
    }
