# Imagen del sandbox (proceso 3.7 Ejecución aislada).
# El worker crea un contenedor temporal con esta imagen por cada intento,
# con estas restricciones (definidas en el código del worker):
#   sin red, sistema de archivos de solo lectura, sin capacidades de Linux,
#   límite de memoria, CPU y procesos, y tiempo máximo de ejecución.
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Usuario sin privilegios que ejecuta el script del analista.
RUN useradd --uid 20000 --no-create-home --shell /usr/sbin/nologin auditor

WORKDIR /trabajo
USER 20000

CMD ["python3", "-c", "print('sandbox listo')"]
