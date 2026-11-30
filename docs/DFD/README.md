# Diagramas de flujo de datos

Diagramas de la plataforma con la notación de Yourdon y Coad. Cada diagrama está en PNG, para el documento, y en `.drawio`, para editarlo en [diagrams.net](https://app.diagrams.net).

| Archivo | Contenido |
|---|---|
| `DFD_Nivel_0` | Diagrama de contexto: Analista, Auditor líder y la plataforma (3.0) |
| `DFD_Nivel_1` | Procesos 3.1 a 3.8, almacenes 3.9 a 3.13 y límites de confianza |
| `DFD_Nivel_2_3.1_Portal` | Acceso, catálogo, envío y consola de supervisión |
| `DFD_Nivel_2_3.4_Recepcion` | Validación del envío, Bandit, almacenamiento y cola |
| `DFD_Nivel_2_3.6_Worker` | Ejecución de verificaciones, comparación y registro |
| `DFD_Nivel_2_3.7_Ejecucion` | Preparación, ejecución y limpieza del contenedor |

## Notación

| Símbolo | Significado |
|---|---|
| Rectángulo verde | Entidad externa |
| Círculo azul | Proceso |
| Círculo doble | Proceso que se detalla en un diagrama de nivel 2 |
| Círculo gris | Proceso de otro diagrama que aparece como referencia |
| Dos líneas horizontales | Almacén de datos |
| Línea punteada naranja | Límite de confianza |

## Relación con el código

| Proceso del DFD | Servicio en `docker-compose.yml` | Carpeta |
|---|---|---|
| 3.1 Portal web | `nginx` y `portal` | `infra/nginx`, `frontend` |
| 3.2, 3.3, 3.4, 3.5, 3.8 | `api` | `backend` |
| 3.6 Worker de auditoría | `worker` | `motor` |
| 3.7 Ejecución aislada | `sandbox` y `proxy-docker` | `infra/sandbox` |
| 3.9, 3.10, 3.13 | `postgres` | `database` |
| 3.11 Archivos privados | volumen `archivos` | |
| 3.12 Cola de trabajos | `redis` | |
