"""Pruebas de la clasificación del resultado (proceso 1.8.3)."""
from clasificacion import APROBADA, FALLIDA, clasificar
from estatico import reprueba, resumir

ETAPAS_OK = [{"nombre": n, "ok": True} for n in
             ("inicio", "remediacion", "validacion", "sanitizacion", "estado_final")]


def test_todas_las_etapas_bien_aprueba():
    assert clasificar([], ETAPAS_OK)[0] == APROBADA


def test_hallazgo_alto_reprueba_aunque_las_etapas_pasen():
    hallazgos = [{"severidad": "HIGH", "linea": 9}]
    estado, motivo = clasificar(hallazgos, ETAPAS_OK)
    assert estado == FALLIDA and "9" in motivo


def test_hallazgo_bajo_no_reprueba():
    assert not reprueba([{"severidad": "LOW", "linea": 1}])


def test_tiempo_excedido_es_auditoria_fallida():
    etapas = ETAPAS_OK[:1] + [{"nombre": "remediacion", "ok": False, "tiempo_excedido": True}]
    estado, motivo = clasificar([], etapas)
    assert estado == FALLIDA and "Tiempo límite" in motivo


def test_excepcion_es_auditoria_fallida():
    etapas = ETAPAS_OK[:1] + [{"nombre": "remediacion", "ok": False, "codigo": 1}]
    assert clasificar([], etapas)[0] == FALLIDA


def test_etapas_incompletas_no_aprueban():
    assert clasificar([], ETAPAS_OK[:3])[0] == FALLIDA


def test_resumen_de_bandit():
    reporte = {"results": [{"test_id": "B602", "test_name": "subprocess_popen_with_shell_equals_true",
                            "issue_severity": "HIGH", "issue_confidence": "HIGH", "line_number": 3,
                            "issue_text": "shell=True"}]}
    assert resumir(reporte)[0]["prueba"] == "B602"
