# Worker de auditoría (procesos 1.7, 1.8 y 1.9 del DFD de nivel 1).
# Toma trabajos de la cola de Redis, analiza el script con Bandit y lo
# ejecuta en un contenedor del sandbox a través del proxy de Docker.
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Pertenece al grupo "plataforma" (10000) para leer los archivos que guarda la API.
RUN groupadd --gid 10000 plataforma \
 && useradd --uid 10003 --gid 10000 --no-create-home --shell /usr/sbin/nologin worker

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

USER worker
CMD ["python", "worker.py"]
