# Motor de auditoría (worker)

Proceso en segundo plano que califica los intentos de los analistas. Cubre los procesos 1.7 Validar sanitización, 1.8 Ejecutar en entorno aislado y 1.9 Verificar estado final del DFD de nivel 1. El nivel 2 del DFD detalla el 1.8.

Responsable: Hugo (rama `motor-auditoria`).

## Cómo funciona

1. La API guarda el intento y lo pone en la cola `auditorias` de Redis.
2. El worker marca el intento como «ejecutando» y lee el caso de la base de datos.
3. Bandit analiza el script del analista (entidad 4.0). Si encuentra algo de severidad media o alta, el intento queda como «Auditoría Fallida» sin ejecutarse.
4. El worker crea un contenedor nuevo con la imagen del sandbox (entidad 5.0). Dentro corre `runner_sandbox.py`, que ejecuta en orden:
   1. el script de inicialización, que crea `/trabajo/app.py` vulnerable;
   2. el script del analista;
   3. `app.py` con las entradas de validación, comparando su salida con la esperada;
   4. el script de sanitización, que intenta explotar la vulnerabilidad;
   5. el script de estado final.
5. Si una etapa falla, lanza una excepción o se pasa de 10 segundos, la auditoría se detiene y el intento queda como «Auditoría Fallida». Si todas pasan, queda como «Aprobada».
6. El resultado de cada etapa se guarda en la tabla `intentos` y el contenedor se borra siempre.

El worker no tiene acceso directo a Docker. Habla con el servicio `proxy-docker`, que solo permite crear, iniciar, detener y borrar contenedores.

## Archivos

| Archivo | Qué hace |
|---|---|
| `worker.py` | Se conecta a Redis y escucha la cola |
| `auditoria.py` | Tarea por intento: Bandit, sandbox, clasificación y registro |
| `estatico.py` | Análisis estático con Bandit (1.7) |
| `sandbox.py` | Crea y destruye el contenedor con sus restricciones (1.8.1 y 1.8.2) |
| `runner_sandbox.py` | Programa que corre dentro del contenedor |
| `clasificacion.py` | Decide si el intento se aprueba o falla (1.8.3) |
| `config.py` | Variables de entorno |

## Variables de entorno

| Variable | Uso |
|---|---|
| `REDIS_URL` | Cola de trabajos |
| `DATABASE_URL` | PostgreSQL con el rol `rol_worker` |
| `DOCKER_HOST` | Dirección del proxy de Docker |
| `UPLOAD_DIR` | Volumen de scripts (solo lectura) |
| `SANDBOX_IMAGE` | Imagen del sandbox |
| `SANDBOX_MEMORIA` | Memoria máxima del contenedor |
| `SANDBOX_CPUS` | CPU máxima del contenedor |

El tiempo límite por etapa lo define cada caso (10 segundos en los casos de demostración).

## Probar

Dentro de la VM:

```bash
cd /vagrant
./scripts/logs.sh worker
```

Debe aparecer la línea `Conectado a Redis, escuchando la cola 'auditorias'`. Las pruebas automáticas del motor están en `tests/`.
