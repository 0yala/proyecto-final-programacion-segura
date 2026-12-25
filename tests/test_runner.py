"""Pruebas del programa que corre dentro del sandbox (proceso 1.8.2).

Se ejecuta en una carpeta temporal y sin matar procesos, para no afectar la
máquina donde corren las pruebas. Las restricciones del contenedor (sin red,
solo lectura, usuario sin privilegios) se prueban dentro de la VM.
"""
import base64
import importlib.util
import io
import json
import os
from contextlib import redirect_stdout

import pytest

from sandbox import FalloSandbox, leer_resultado

RUTA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "motor", "runner_sandbox.py")

INICIO = "open('app.py', 'w').write('print(input().upper())')\n"


@pytest.fixture()
def runner(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("runner_sandbox", RUTA)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    monkeypatch.setattr(modulo, "TRABAJO", str(tmp_path))
    monkeypatch.setattr(modulo, "matar_los_demas", lambda: None)
    monkeypatch.setattr(modulo, "no_volcable", lambda: None)
    return modulo


def correr(runner, monkeypatch, remediacion, sanitizacion="pass", estado="pass", limite=3):
    carga = {"limite": limite, "inicio": INICIO, "remediacion": remediacion, "entradas": "hola\n",
             "salida_esperada": "HOLA\n", "sanitizacion": sanitizacion, "estado_final": estado}
    monkeypatch.setenv("CARGA", base64.b64encode(json.dumps(carga).encode()).decode())
    salida = io.StringIO()
    with redirect_stdout(salida):
        runner.principal()
    return {e["nombre"]: e for e in leer_resultado(salida.getvalue())}


def test_todas_las_etapas(runner, monkeypatch):
    etapas = correr(runner, monkeypatch, "print('sin cambios')")
    assert all(e["ok"] for e in etapas.values()) and len(etapas) == 5


def test_bucle_infinito_se_corta(runner, monkeypatch):
    etapas = correr(runner, monkeypatch, "while True:\n    pass\n", limite=1)
    assert etapas["remediacion"]["tiempo_excedido"] and "validacion" not in etapas


def test_excepcion_detiene_la_auditoria(runner, monkeypatch):
    etapas = correr(runner, monkeypatch, "raise ValueError('x')")
    assert not etapas["remediacion"]["ok"] and "ValueError" in etapas["remediacion"]["error"]


def test_salida_distinta_falla_la_validacion(runner, monkeypatch):
    etapas = correr(runner, monkeypatch, "open('app.py', 'w').write('print(1)')")
    assert etapas["validacion"]["coincide"] is False


def test_sanitizacion_que_falla(runner, monkeypatch):
    etapas = correr(runner, monkeypatch, "pass", sanitizacion="import sys; sys.exit(1)")
    assert not etapas["sanitizacion"]["ok"] and "estado_final" not in etapas


def test_el_script_no_ve_la_carga(runner, monkeypatch):
    etapas = correr(runner, monkeypatch, "import os; assert 'CARGA' not in os.environ")
    assert etapas["remediacion"]["ok"]


def test_se_toma_la_ultima_linea_marcada():
    registro = '###RESULTADO###[{"nombre": "falso"}]\n###RESULTADO###[{"nombre": "real"}]\n'
    assert leer_resultado(registro)[0]["nombre"] == "real"


def test_sin_resultado_es_error():
    with pytest.raises(FalloSandbox):
        leer_resultado("nada")
