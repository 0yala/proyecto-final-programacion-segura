# Portal web (frontend)

Aplicación Flask que ven los analistas y el auditor líder. Es el proceso 3.1 del DFD y el único servicio al que llega Nginx. Para todo lo demás llama a la API interna.

Responsable: Diego (rama `frontend-acceso`).

| Subproceso | Qué hace |
|---|---|
| 3.1.1 | Acceso y sesión web (inicio y cierre de sesión) |
| 3.1.2 | Catálogo de incidentes STRIDE |
| 3.1.3 | Envío de soluciones y consulta del resultado |
| 3.1.4 | Consola de supervisión del auditor |

## Estructura

```
frontend/
├── Dockerfile
├── requirements.txt
├── wsgi.py                 entrada para Gunicorn
├── portal/
│   ├── __init__.py         crea la aplicación
│   └── config.py           variables de entorno y cookies seguras
├── templates/              plantillas HTML (Jinja2)
└── static/css/             estilos propios
```

## Reglas para las plantillas

Nginx envía una política de contenido (CSP) que solo permite recursos del propio sitio. Por eso:

1. Los estilos van en `static/css/`, nunca en atributos `style=""` ni en etiquetas `<style>`.
2. El JavaScript va en `static/js/`, nunca dentro del HTML ni en atributos como `onclick`.
3. Si se usa Bootstrap, se descarga y se guarda en `static/`. Los enlaces a CDN quedan bloqueados.
4. Todo formulario lleva `{{ csrf_token() }}` en un campo oculto.
5. Jinja2 escapa las variables automáticamente. No uses el filtro `|safe` con datos del usuario.

## Probar

Desde tu equipo, abre `https://localhost:8443`. El navegador mostrará una advertencia por el certificado autofirmado. Acéptala y debe aparecer la página de inicio.
