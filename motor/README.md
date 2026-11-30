# Motor de auditoría (worker)

Proceso en segundo plano que califica los intentos de los analistas. Corresponde al proceso 3.6 del DFD y usa el sandbox (3.7) para ejecutar cada script.

Responsable: Hugo (rama `motor-auditoria`).

## Cómo funciona

1. La API guarda el intento y lo pone en la cola `auditorias` de Redis.
2. El worker toma el trabajo y lee el caso STRIDE de la base de datos.
3. Crea un contenedor temporal con la imagen del sandbox. Le copia el script de inicio, la solución del analista, las entradas y los scripts de verificación.
4. Espera el resultado con tiempo límite. Si el script falla, lanza una excepción o se pasa del tiempo, el intento queda como «Auditoría Fallida».
5. Compara la salida obtenida con la esperada, revisa la sanitización y el estado final, y guarda el resultado en la tabla `intentos`.

El worker no tiene acceso directo a Docker. Habla con el servicio `proxy-docker`, que solo permite crear, iniciar, detener y borrar contenedores.

## Variables de entorno

| Variable | Uso |
|---|---|
| `REDIS_URL` | Cola de trabajos |
| `DATABASE_URL` | PostgreSQL con el rol `rol_worker` |
| `DOCKER_HOST` | Dirección del proxy de Docker |
| `UPLOAD_DIR` | Carpeta de archivos subidos (solo lectura) |
| `SANDBOX_IMAGE` | Imagen del sandbox |
| `SANDBOX_TIMEOUT_SEG` | Tiempo máximo por intento |
| `SANDBOX_MEMORIA` | Memoria máxima del contenedor |
| `SANDBOX_CPUS` | CPU máxima del contenedor |

## Probar

Dentro de la VM:

```bash
cd /vagrant
./scripts/logs.sh worker
```

Debe aparecer la línea `Conectado a Redis, escuchando la cola 'auditorias'`.
