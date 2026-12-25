# Diagramas de flujo de datos

Diagramas de la plataforma con la notación de Yourdon y Coad, en el estilo de los ejemplos de clase. Los tres niveles están en PNG, para el documento, y juntos en `DFD_Nivel_0_1_y_2.drawio`, para editarlos en [diagrams.net](https://app.diagrams.net).

| Archivo | Contenido |
|---|---|
| `DFD_Nivel_0.png` | Contexto: la plataforma (1.0) con el Analista (2.0), el Auditor líder (3.0), la herramienta de análisis estático (4.0) y el servidor de pruebas aislado (5.0) |
| `DFD_Nivel_1.png` | Siete procesos (1.1, 1.3, 1.5, 1.7, 1.8, 1.9 y 1.11) y cuatro almacenes (1.2, 1.4, 1.6 y 1.10) |
| `DFD_Nivel_2.png` | Detalle del proceso 1.8 Ejecutar en entorno aislado: 1.8.1, 1.8.2 y 1.8.3 |

## Notación

| Símbolo | Significado |
|---|---|
| Rectángulo | Entidad externa humana |
| Círculo con número X.0 | Sistema externo |
| Círculo | Proceso |
| Círculo doble | La plataforma en el nivel 0, o un proceso que se detalla en el nivel 2 |
| Dos líneas horizontales | Almacén de datos |
| Línea punteada | Frontera de confianza |

## Relación con el código

| Elemento del DFD | Servicio | Carpeta |
|---|---|---|
| 1.1, 1.3, 1.5, 1.11 | `api` | `backend/api` |
| 1.7, 1.8, 1.9 | `worker` | `motor` |
| 4.0 Herramienta de análisis estático | Bandit dentro del `worker` | `motor/estatico.py` |
| 5.0 Servidor de pruebas aislado | contenedor del `sandbox` | `infra/sandbox`, `motor/sandbox.py` |
| 1.2, 1.4, 1.10 | `postgres` | `database` |
| 1.6 Scripts | volumen `archivos` | |
