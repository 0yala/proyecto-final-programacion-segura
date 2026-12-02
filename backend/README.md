# API (backend)

Servicio interno con Flask. Solo es accesible desde el portal, por la red `aplicacion` de Docker, y valida el JWT en cada petición. Cubre estos procesos del DFD de nivel 1:

| Proceso | Qué hace |
|---|---|
| 3.2 | Autenticación y emisión de JWT |
| 3.3 | Gestión de casos STRIDE |
| 3.4 | Recepción y validación de soluciones |
| 3.5 | Evaluación estática con Bandit |
| 3.8 | Consulta de resultados y reportes |

Responsable: William (rama `backend-casos`).

## Estructura

```
backend/
├── Dockerfile          imagen con usuario sin privilegios
├── requirements.txt    dependencias con versión fija
├── wsgi.py             entrada para Gunicorn
└── api/
    ├── __init__.py     crea la aplicación y registra los módulos
    └── config.py       lee las variables de entorno
```

## Variables de entorno

Las define `docker-compose.yml` a partir del archivo `.env`.

| Variable | Uso |
|---|---|
| `API_SECRET_KEY` | Clave interna de Flask |
| `JWT_SECRET` | Firma de los tokens JWT |
| `DATABASE_URL` | Conexión a PostgreSQL con el rol `rol_api` |
| `REDIS_URL` | Conexión a la cola de trabajos |
| `UPLOAD_DIR` | Carpeta privada de archivos subidos (3.11) |

## Probar

Dentro de la VM:

```bash
cd /vagrant
docker compose exec api python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/salud').read())"
```

Debe responder `{"estado":"ok","servicio":"api"}`.
