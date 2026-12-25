"""Programa que corre DENTRO del contenedor sandbox (proceso 1.8.2).

El worker no copia archivos al contenedor: pasa este código con "python3 -c"
y los scripts del caso en la variable CARGA (JSON en base64). Aquí se
ejecutan las etapas en orden y al final se imprime una sola línea con el
resultado en JSON, marcada con ###RESULTADO###.

Defensas dentro del contenedor:
  * El proceso se marca como "no volcable": ningún otro proceso del mismo
    usuario puede leer su memoria ni /proc/1/environ, donde viaja la carga.
  * Cada etapa corre con un entorno mínimo, sin la variable CARGA.
  * Al terminar cada etapa se matan todos los demás procesos, para que el
    script del analista no deje procesos ocultos que alteren las pruebas.
  * Los scripts de verificación se escriben en disco hasta que les toca.
  * Los procesos hijos tienen un tope de procesos (contra bombas fork) y son
    los primeros que el kernel mata si se acaba la memoria.
"""
import base64
import ctypes
import json
import os
import resource
import signal
import subprocess  # nosec B404: ejecutar scripts es el propósito del sandbox
import sys
import time

TRABAJO = "/trabajo"
MARCA = "###RESULTADO###"
MAX_TEXTO = 4000
MAX_PROCESOS = 32
ENTORNO = {
    "PATH": "/usr/local/bin:/usr/bin:/bin",
    "HOME": TRABAJO,
    "LANG": "C.UTF-8",
    "PYTHONDONTWRITEBYTECODE": "1",
    "PYTHONIOENCODING": "utf-8",
}


def no_volcable() -> None:
    try:
        ctypes.CDLL(None).prctl(4, 0, 0, 0, 0)  # PR_SET_DUMPABLE = 4
    except (OSError, AttributeError):
        pass


def matar_los_demas() -> None:
    propio = os.getpid()
    for nombre in os.listdir("/proc"):
        if nombre.isdigit() and int(nombre) != propio:
            try:
                os.kill(int(nombre), signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass


def preparar_hijo() -> None:
    try:
        with open("/proc/self/oom_score_adj", "w") as ajuste:
            ajuste.write("1000")
    except OSError:
        pass
    resource.setrlimit(resource.RLIMIT_NPROC, (MAX_PROCESOS, MAX_PROCESOS))


def recortar(texto: str) -> str:
    return texto if len(texto) <= MAX_TEXTO else texto[:MAX_TEXTO] + "\n[salida recortada]"


def normalizar(texto: str) -> str:
    return "\n".join(linea.rstrip() for linea in texto.strip().splitlines())


def ejecutar(nombre: str, archivo: str, codigo: str | None, entrada: str, limite: int) -> dict:
    ruta = os.path.join(TRABAJO, archivo)
    if codigo is not None:
        with open(ruta, "w", encoding="utf-8") as destino:
            destino.write(codigo)
    inicio = time.monotonic()
    etapa = {"nombre": nombre, "tiempo_excedido": False}
    try:
        proceso = subprocess.Popen([sys.executable, "-I", ruta], stdin=subprocess.PIPE,  # nosec B603
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                   env=ENTORNO, cwd=TRABAJO, errors="replace",
                                   preexec_fn=preparar_hijo)
        try:
            salida, error = proceso.communicate(entrada, timeout=limite)
        except subprocess.TimeoutExpired:
            # Se matan el script y cualquier proceso que haya dejado vivo; así
            # se cierran las tuberías y se puede leer lo que alcanzó a imprimir.
            etapa["tiempo_excedido"] = True
            proceso.kill()
            matar_los_demas()
            salida, error = proceso.communicate()
        etapa.update(codigo=None if etapa["tiempo_excedido"] else proceso.returncode,
                     salida=recortar(salida or ""), error=recortar(error or ""))
    except FileNotFoundError:
        etapa.update(codigo=None, salida="", error=f"No existe {archivo}")
    finally:
        matar_los_demas()
        if codigo is not None and nombre in ("sanitizacion", "estado_final", "inicio"):
            try:
                os.remove(ruta)
            except OSError:
                pass
    etapa["duracion_ms"] = int((time.monotonic() - inicio) * 1000)
    etapa["ok"] = etapa["codigo"] == 0 and not etapa["tiempo_excedido"]
    return etapa


def principal() -> None:
    no_volcable()
    carga = json.loads(base64.b64decode(os.environ.pop("CARGA")).decode("utf-8"))
    limite = int(carga["limite"])
    etapas = []

    pasos = [
        ("inicio", "inicio.py", carga["inicio"], ""),
        ("remediacion", "remediacion.py", carga["remediacion"], ""),
        ("validacion", "app.py", None, carga["entradas"]),
        ("sanitizacion", "sanitizacion.py", carga["sanitizacion"], ""),
        ("estado_final", "estado_final.py", carga["estado_final"], ""),
    ]
    for nombre, archivo, codigo, entrada in pasos:
        etapa = ejecutar(nombre, archivo, codigo, entrada, limite)
        if nombre == "validacion" and etapa["ok"]:
            etapa["coincide"] = normalizar(etapa["salida"]) == normalizar(carga["salida_esperada"])
            etapa["ok"] = etapa["coincide"]
        etapas.append(etapa)
        if not etapa["ok"]:
            break
    print(MARCA + json.dumps(etapas, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    principal()
