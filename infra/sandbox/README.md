# Imagen del sandbox

Esta carpeta define la imagen donde se ejecutan los scripts de los analistas (proceso 3.7 del DFD). No es un servicio que quede encendido. El worker crea un contenedor nuevo con esta imagen para cada intento y lo destruye al terminar.

La imagen se construye sola en cada `vagrant up`. Si la cambias, puedes reconstruirla a mano dentro de la VM:

```bash
cd /vagrant
docker compose --profile herramientas build sandbox
```

## Restricciones de cada contenedor

El worker aplica estas opciones al crear el contenedor:

| Opción | Valor | Para qué sirve |
|---|---|---|
| Red | ninguna | El script no puede conectarse a nada |
| Sistema de archivos | solo lectura | El script no puede modificar la imagen |
| Carpetas temporales | `/trabajo` y `/srv/target` en memoria | Espacio para el escenario y la solución |
| Usuario | 20000 (`auditor`) | Sin permisos de root |
| Capacidades | se quitan todas | Sin privilegios del kernel |
| Memoria | 128 MB (`SANDBOX_MEMORIA`) | Evita que agote la RAM de la VM |
| CPU | 0.5 núcleos (`SANDBOX_CPUS`) | Evita que acapare el procesador |
| Procesos | 64 como máximo | Evita bombas de procesos |
| Tiempo | 10 s (`SANDBOX_TIMEOUT_SEG`) | Si se pasa, el intento queda como «Auditoría Fallida» |

Los valores entre paréntesis se cambian en el archivo `.env`.
