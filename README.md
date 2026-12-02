# Plataforma de Auditoría Empresarial y Validación de Reglas STRIDE

Proyecto final de Programación Segura, Equipo 2, Universidad Veracruzana.

Los analistas suben scripts de remediación y la plataforma los ejecuta en un contenedor aislado para calificarlos contra casos de seguridad STRIDE que publica el auditor líder. Si un script falla, lanza una excepción o se pasa del tiempo, el intento queda como «Auditoría Fallida».

Todo corre dentro de una máquina virtual Debian creada con Vagrant, así que la instalación es la misma en Windows y en Linux.

## Arquitectura

| Servicio | Tecnología | Proceso del DFD |
|---|---|---|
| `nginx` | Nginx 1.28 (HTTPS) | Entrada de la plataforma |
| `portal` | Flask | 3.1 Portal web |
| `api` | Flask, Bandit | 3.2 a 3.5 y 3.8 |
| `worker` | RQ | 3.6 Worker de auditoría |
| `sandbox` | Docker | 3.7 Ejecución aislada |
| `postgres` | PostgreSQL 16 | 3.9, 3.10 y 3.13 |
| `redis` | Redis 7 | 3.12 Cola de trabajos |
| `proxy-docker` | docker-socket-proxy | Control limitado de Docker para el worker |

Los diagramas están en [`docs/DFD`](docs/DFD).

## Requisitos

| Programa | Versión |
|---|---|
| VirtualBox | 7.1 o 7.2 |
| Vagrant | 2.4.9 o más reciente |
| Git o GitHub Desktop | cualquiera reciente |

Tu equipo necesita 8 GB de RAM como mínimo (la VM usa 4 GB) y unos 10 GB libres en disco. La guía paso a paso para cada sistema está en [`docs/INSTALACION.md`](docs/INSTALACION.md).

## Inicio rápido

En una terminal (PowerShell en Windows), dentro de la carpeta del repositorio:

```bash
vagrant up
```

La primera vez tarda entre 10 y 20 minutos porque descarga Debian, instala Docker y construye las imágenes. Las siguientes veces tarda uno o dos minutos.

Al terminar, abre en el navegador:

```
https://localhost:8443
```

El navegador avisará que el certificado no es de confianza porque es autofirmado. Acepta la advertencia para continuar.

Para confirmar que todo está bien:

```bash
vagrant ssh -c "cd /vagrant && ./scripts/estado.sh"
```

## Comandos de uso diario

Desde tu equipo:

| Comando | Qué hace |
|---|---|
| `vagrant up` | Enciende la VM y levanta la plataforma |
| `vagrant halt` | Apaga la VM sin perder datos |
| `vagrant ssh` | Entra a la VM |
| `vagrant provision` | Vuelve a ejecutar la configuración |
| `vagrant destroy` | Borra la VM y todos sus datos |

Dentro de la VM (`vagrant ssh` y luego `cd /vagrant`):

| Comando | Qué hace |
|---|---|
| `./scripts/levantar.sh` | Reconstruye y levanta los servicios después de un cambio de código |
| `./scripts/estado.sh` | Revisa servicios y seguridad, y guarda el resultado en `evidencias/estado.txt` |
| `./scripts/logs.sh api` | Muestra los registros de un servicio |
| `./scripts/detener.sh` | Detiene los servicios |
| `./scripts/reiniciar_datos.sh` | Borra la base de datos y empieza desde cero |

## Estructura del repositorio

```
.
├── Vagrantfile            máquina virtual
├── docker-compose.yml     servicios, redes y volúmenes
├── .env.example           plantilla de variables (el .env real se genera solo)
├── infra/
│   ├── vagrant/           instalación de Docker y arranque
│   ├── docker/            configuración del daemon de Docker
│   ├── nginx/             HTTPS y cabeceras de seguridad
│   └── sandbox/           imagen donde se ejecutan los scripts
├── frontend/              portal web
├── backend/               API interna
├── motor/                 worker de auditoría
├── database/              esquema y roles de PostgreSQL
├── scripts/               operación de la plataforma
├── tests/                 pruebas
└── docs/                  diagramas, instalación y flujo de trabajo
```

## Equipo

| Integrante | Rama | Responsabilidad |
|---|---|---|
| Oscar Arturo Ayala Morales (líder) | `seguridad-integracion` | Infraestructura, sandbox, documentación e integración |
| William De Jesús Carmona Chi | `backend-casos` | API, base de datos y casos STRIDE |
| Diego Uriel Valerio Mora | `frontend-acceso` | Portal web, acceso y casos de demostración |
| Hugo Peralta Galván | `motor-auditoria` | Diagramas DFD, worker de auditoría y sus pruebas |

Nadie sube cambios directo a `main`. Cada quien trabaja en su rama y abre un Pull Request que revisa otro integrante. El procedimiento completo está en [`docs/FLUJO_GIT.md`](docs/FLUJO_GIT.md).

## Seguridad de la infraestructura

La plataforma recibe código escrito por terceros, así que la configuración parte de que ese código puede ser malicioso.

1. Los scripts de los analistas corren en contenedores temporales sin red, con sistema de archivos de solo lectura, sin privilegios y con límites de memoria, CPU, procesos y tiempo.
2. El worker no toca el socket de Docker. Pasa por un proxy que solo permite crear, iniciar, detener y borrar contenedores.
3. La base de datos, Redis y la API están en redes internas de Docker, sin salida a Internet ni puertos publicados. Solo Nginx recibe conexiones de fuera.
4. Nginx exige TLS 1.2 o 1.3, oculta su versión, envía cabeceras de seguridad (CSP, X-Frame-Options, nosniff), limita los intentos de inicio de sesión y rechaza envíos de más de 2 MB.
5. Los contenedores de la aplicación corren con usuarios sin privilegios, sin capacidades de Linux y con sistema de archivos de solo lectura.
6. La API y el worker entran a PostgreSQL con roles de permisos mínimos. Ninguno puede borrar ni modificar la bitácora.
7. Las contraseñas y claves se generan al azar en cada equipo y nunca se suben al repositorio.
8. Todo corre dentro de una VM. Si un script lograra salir de su contenedor, quedaría dentro de la VM y no en tu sistema operativo.
