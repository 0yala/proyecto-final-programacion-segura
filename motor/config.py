"""Configuración del worker leída de variables de entorno."""
import os

CONFIG = {
    "DATABASE_URL": os.environ.get("DATABASE_URL", ""),
    "REDIS_URL": os.environ.get("REDIS_URL", ""),
    "DOCKER_HOST": os.environ.get("DOCKER_HOST", "tcp://proxy-docker:2375"),
    "UPLOAD_DIR": os.environ.get("UPLOAD_DIR", "/datos/archivos"),
    "SANDBOX_IMAGE": os.environ.get("SANDBOX_IMAGE", "auditoria-sandbox:1.0"),
    "SANDBOX_MEMORIA": os.environ.get("SANDBOX_MEMORIA", "128m"),
    "SANDBOX_CPUS": os.environ.get("SANDBOX_CPUS", "0.5"),
}
