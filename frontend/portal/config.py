"""Configuración del portal leída de variables de entorno."""
import os
from datetime import timedelta


class ErrorConfiguracion(RuntimeError):
    """Falta una variable de entorno obligatoria."""


def _obligatoria(nombre: str) -> str:
    valor = os.environ.get(nombre, "").strip()
    if not valor:
        raise ErrorConfiguracion(f"Falta la variable de entorno {nombre}")
    return valor


def cargar_configuracion() -> dict:
    return {
        "SECRET_KEY": _obligatoria("PORTAL_SECRET_KEY"),
        "API_URL": _obligatoria("API_URL"),
        # Cookie de sesión: solo por HTTPS, inaccesible desde JavaScript
        # y sin enviarse desde otros sitios (protege contra CSRF y robo de sesión).
        "SESSION_COOKIE_NAME": "sesion",
        "SESSION_COOKIE_SECURE": True,
        "SESSION_COOKIE_HTTPONLY": True,
        "SESSION_COOKIE_SAMESITE": "Strict",
        "PERMANENT_SESSION_LIFETIME": timedelta(minutes=30),
        # Protección CSRF de Flask-WTF en todos los formularios.
        "WTF_CSRF_ENABLED": True,
        "WTF_CSRF_TIME_LIMIT": 1800,
        "MAX_CONTENT_LENGTH": 2 * 1024 * 1024,
    }
