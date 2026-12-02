# API interna (procesos 3.2 a 3.5 y 3.8 del DFD).
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Usuario sin privilegios. El grupo "plataforma" (10000) lo comparte con
# el worker para que este pueda leer los archivos subidos.
RUN groupadd --gid 10000 plataforma \
 && useradd --uid 10002 --gid 10000 --no-create-home --shell /usr/sbin/nologin api \
 && install -d -o api -g plataforma -m 2750 /datos/archivos

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

USER api
EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-", "wsgi:app"]
