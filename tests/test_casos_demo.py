"""Corre los dos casos STRIDE de demostración con sus soluciones de ejemplo.

Los scripts de los casos usan la ruta /trabajo, como dentro del sandbox. Si
esa carpeta no existe o no se puede escribir, la prueba se omite.
"""
import importlib.util
import io
import os
import shutil
from contextlib import redirect_stdout

import pytest

import estatico
from clasificacion import APROBADA, FALLIDA, clasificar
from sandbox import leer_resultado, preparar_carga

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASOS = os.path.join(RAIZ, "casos")

pytestmark = pytest.mark.skipif(not os.access("/trabajo", os.W_OK),
                                reason="se necesita la carpeta /trabajo con permiso de escritura")


def _caso(nombre):
    leer = lambda archivo: open(os.path.join(CASOS, nombre, archivo), encoding="utf-8").read()  # noqa: E731
    return {"tiempo_limite_seg": 5, "script_inicio": leer("inicio.py"), "entradas": leer("entradas.txt"),
            "salida_esperada": leer("salida_esperada.txt"),
            "script_sanitizacion": leer("sanitizacion.py"), "script_estado_final": leer("estado_final.py")}


@pytest.mark.parametrize("caso, solucion, esperado", [
    ("01_inyeccion_comandos", "correcta", APROBADA),
    ("01_inyeccion_comandos", "incompleta", FALLIDA),
    ("01_inyeccion_comandos", "insegura", FALLIDA),
    ("02_recorrido_rutas", "correcta", APROBADA),
    ("02_recorrido_rutas", "incompleta", FALLIDA),
    ("02_recorrido_rutas", "tramposa", FALLIDA),
])
def test_caso_demo(caso, solucion, esperado, monkeypatch):
    for nombre in os.listdir("/trabajo"):
        ruta = os.path.join("/trabajo", nombre)
        shutil.rmtree(ruta) if os.path.isdir(ruta) else os.remove(ruta)
    spec = importlib.util.spec_from_file_location("runner", os.path.join(RAIZ, "motor", "runner_sandbox.py"))
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    monkeypatch.setattr(runner, "matar_los_demas", lambda: None)
    monkeypatch.setattr(runner, "no_volcable", lambda: None)

    ruta = os.path.join(CASOS, caso, "soluciones", f"{solucion}.py")
    hallazgos = estatico.analizar(ruta)
    etapas = [{"nombre": "analisis_estatico", "ok": False}]
    if not estatico.reprueba(hallazgos):
        monkeypatch.setenv("CARGA", preparar_carga(_caso(caso), open(ruta, encoding="utf-8").read()))
        salida = io.StringIO()
        with redirect_stdout(salida):
            runner.principal()
        etapas = leer_resultado(salida.getvalue())
    assert clasificar(hallazgos, etapas)[0] == esperado
