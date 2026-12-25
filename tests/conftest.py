"""Configuración común de las pruebas: hace importables el motor y la API."""
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "motor"))
sys.path.insert(0, os.path.join(RAIZ, "backend"))
