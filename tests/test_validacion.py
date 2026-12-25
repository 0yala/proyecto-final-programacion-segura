"""Pruebas de la validación de scripts y casos (API, proceso 1.5)."""
import pytest

from api.validacion import EntradaInvalida, validar_caso, validar_script

LIMITE = 64 * 1024


def test_acepta_script_valido():
    assert validar_script("solucion.py", b"print('hola')\n", LIMITE) == "print('hola')\n"


@pytest.mark.parametrize("nombre, datos, mensaje", [
    ("solucion.txt", b"print(1)", ".py"),
    ("solucion.py", b"", "vacío"),
    ("solucion.py", b"x" * (LIMITE + 1), "64 KB"),
    ("solucion.py", b"print(1)\x00", "binarios"),
    ("solucion.py", "print('ñ')".encode("latin-1"), "UTF-8"),
    ("solucion.py", b"def (:", "sintaxis"),
])
def test_rechaza_script_invalido(nombre, datos, mensaje):
    with pytest.raises(EntradaInvalida, match=mensaje):
        validar_script(nombre, datos, LIMITE)


def _caso(**cambios):
    base = {"titulo": "Caso", "categoria_stride": "divulgacion", "descripcion": "Descripción",
            "script_inicio": "print(1)", "entradas": "", "salida_esperada": "1",
            "script_sanitizacion": "pass", "script_estado_final": "pass", "tiempo_limite_seg": 10}
    base.update(cambios)
    return base


def test_caso_valido():
    assert validar_caso(_caso())["tiempo_limite_seg"] == 10


@pytest.mark.parametrize("cambios, mensaje", [
    ({"categoria_stride": "otra"}, "categoría"),
    ({"script_inicio": "print(1"}, "sintaxis"),
    ({"tiempo_limite_seg": 99}, "entre 1 y 60"),
    ({"salida_esperada": "  "}, "salida esperada"),
    ({"titulo": ""}, "obligatorios"),
])
def test_caso_invalido(cambios, mensaje):
    with pytest.raises(EntradaInvalida, match=mensaje):
        validar_caso(_caso(**cambios))
