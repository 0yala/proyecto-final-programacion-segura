# Flujo de trabajo con Git

Todos usamos GitHub Desktop y seguimos las mismas reglas para que `main` siempre funcione.

## Reglas

1. Nadie sube cambios directamente a `main`.
2. Cada quien trabaja en su propia rama.
3. Los cambios llegan a `main` por Pull Request y otro integrante los revisa y aprueba antes del merge.
4. Cada integrante modifica solo las carpetas de su módulo. Los archivos compartidos (`docker-compose.yml`, `Vagrantfile`, `.env.example`) solo los cambia Oscar.
5. El archivo `.env` y los certificados nunca se suben. Ya están en `.gitignore`.

| Integrante | Rama | Carpetas |
|---|---|---|
| Oscar | `seguridad-integracion` | raíz del repo, `infra/`, `scripts/`, `docs/` (excepto `docs/DFD`) |
| William | `backend-casos` | `backend/`, `database/` |
| Diego | `frontend-acceso` | `frontend/` |
| Hugo | `motor-auditoria` | `motor/`, `docs/DFD/`, `tests/` |

## Trabajo diario

1. En Current Branch elige tu rama.
2. Pulsa Fetch origin para traer lo último.
3. Haz tus cambios y pruébalos dentro de la VM (`./scripts/levantar.sh`).
4. En GitHub Desktop revisa que solo aparezcan archivos de tu módulo.
5. Escribe el mensaje del commit en Summary y pulsa Commit to tu-rama.
6. Pulsa Push origin.

## Mensajes de commit

Escribe en español, en infinitivo, y di qué cambia. Que quepa en una línea.

| Bien | Mal |
|---|---|
| `Agregar validación de extensión en la carga de scripts` | `cambios` |
| `Corregir tiempo límite del sandbox` | `ya quedó` |
| `Crear tabla de bitácora` | `update` |

Es mejor hacer varios commits pequeños que uno enorme. Cada commit debe dejar el proyecto funcionando.

## Abrir un Pull Request

1. Después de Push origin, GitHub Desktop muestra el botón Create Pull Request. Púlsalo.
2. En GitHub revisa que diga `base: main` y `compare: tu-rama`.
3. En la descripción escribe qué hiciste y cómo se prueba.
4. Pide revisión a otro integrante en Reviewers.

## Revisar un Pull Request

Quien revisa abre la pestaña Files changed y comprueba lo siguiente antes de aprobar:

- [ ] Solo cambian archivos del módulo de esa persona.
- [ ] No hay contraseñas, claves ni archivos `.env` en el código.
- [ ] Las entradas del usuario se validan antes de usarse.
- [ ] Las consultas a la base usan parámetros, nunca cadenas concatenadas.
- [ ] Los errores no muestran detalles internos al usuario.
- [ ] Nada ejecuta comandos del sistema con datos del usuario.
- [ ] El proyecto levanta con `./scripts/levantar.sh` y `./scripts/estado.sh` sale en orden.

Si todo está bien, pulsa Review changes, elige Approve y envía. Después Oscar hace el merge.

## Actualizar tu rama cuando cambia main

Cuando alguien más fusiona su trabajo, tu rama no se actualiza sola. Para traer esos cambios:

1. En Current Branch cambia a `main`.
2. Pulsa Fetch origin y después Pull origin.
3. Vuelve a tu rama en Current Branch.
4. Entra a Branch, elige Merge into current branch, selecciona `main` y confirma.
5. Pulsa Push origin.

Hazlo antes de empezar a trabajar cada día y antes de abrir un Pull Request.

## Si aparece un conflicto

Un conflicto ocurre cuando dos personas cambiaron las mismas líneas. GitHub Desktop lo marca y te deja abrir el archivo en tu editor. Dentro verás algo así:

```
<<<<<<< HEAD
tu versión
=======
la versión de main
>>>>>>> main
```

Deja la versión correcta, borra las tres líneas de marcas y guarda. Luego vuelve a GitHub Desktop y termina el merge. Si el conflicto está en un archivo que no es de tu módulo, avisa al dueño antes de tocarlo.
