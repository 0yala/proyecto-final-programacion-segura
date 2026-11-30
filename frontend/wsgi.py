"""Punto de entrada de Gunicorn para el portal."""
from portal import crear_app

app = crear_app()
