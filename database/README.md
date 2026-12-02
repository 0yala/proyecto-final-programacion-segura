# Base de datos

PostgreSQL 16 guarda los almacenes 3.9, 3.10 y 3.13 del DFD. Los scripts de `init/` se ejecutan una sola vez, la primera vez que se crea el volumen de datos, y en orden alfabético:

| Archivo | Qué hace |
|---|---|
| `01_esquema.sql` | Crea las tablas `usuarios`, `casos`, `intentos` y `bitacora` |
| `02_roles.sh` | Crea `rol_api` y `rol_worker` con permisos mínimos |

Responsable: William (rama `backend-casos`).

## Permisos por rol

| Tabla | rol_api | rol_worker |
|---|---|---|
| usuarios | leer, insertar, actualizar | ninguno |
| casos | leer, insertar, actualizar | leer |
| intentos | leer, insertar, actualizar | leer, actualizar |
| bitacora | leer, insertar | insertar |

Ninguno de los dos roles puede borrar filas, y en la bitácora tampoco pueden modificar registros. Por eso la bitácora sirve como evidencia ante el repudio (la R de STRIDE).

## Aplicar cambios al esquema

PostgreSQL no vuelve a ejecutar estos scripts si la base ya existe. Después de modificarlos, dentro de la VM:

```bash
cd /vagrant
./scripts/reiniciar_datos.sh
```

Este comando borra todos los datos de prueba.

## Consultar la base a mano

```bash
cd /vagrant
docker compose exec postgres psql -U admin_bd -d auditoria
```
