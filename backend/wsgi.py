"""Punto de entrada de Gunicorn para la API."""
from api import crear_app

app = crear_app()
