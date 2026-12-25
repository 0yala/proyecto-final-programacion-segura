"""Pruebas del control de acceso de la API (no necesitan base de datos)."""
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from api import crear_app, seguridad

SECRETO = "s" * 64


@pytest.fixture()
def cliente(monkeypatch):
    monkeypatch.setattr(seguridad, "registrar", lambda *a, **k: None)
    app = crear_app({"SECRET_KEY": "k" * 64, "JWT_SECRET": SECRETO, "JWT_MINUTOS": 30,
                     "DATABASE_URL": "postgresql+psycopg://x:y@localhost:1/z",
                     "REDIS_URL": "redis://localhost:1/0", "MAX_CONTENT_LENGTH": 1024},
                    con_semillas=False)
    return app.test_client()


def token(rol="analista", clave=SECRETO, minutos=10, algoritmo="HS256"):
    datos = {"sub": "1", "rol": rol, "exp": datetime.now(timezone.utc) + timedelta(minutes=minutos)}
    return jwt.encode(datos, clave, algorithm=algoritmo)


def test_salud(cliente):
    assert cliente.get("/salud").json["estado"] == "ok"


def test_sin_token_401(cliente):
    assert cliente.get("/reportes/resumen").status_code == 401


def test_firma_falsa_401(cliente):
    r = cliente.get("/reportes/resumen", headers={"Authorization": "Bearer " + token(clave="x" * 64)})
    assert r.status_code == 401


def test_token_vencido_401(cliente):
    r = cliente.get("/reportes/resumen", headers={"Authorization": "Bearer " + token(minutos=-1)})
    assert r.status_code == 401 and "expiró" in r.json["error"]


def test_alg_none_401(cliente):
    falso = jwt.encode({"sub": "1", "rol": "auditor", "exp": 9999999999}, None, algorithm="none")
    assert cliente.get("/bitacora", headers={"Authorization": "Bearer " + falso}).status_code == 401


def test_analista_no_ve_reportes_403(cliente):
    r = cliente.get("/reportes/resumen", headers={"Authorization": "Bearer " + token("analista")})
    assert r.status_code == 403


def test_auditor_no_envia_scripts_403(cliente):
    r = cliente.post("/casos/1/intentos", headers={"Authorization": "Bearer " + token("auditor")})
    assert r.status_code == 403


def test_errores_sin_detalle_interno(cliente):
    assert cliente.get("/no-existe").json == {"error": "Recurso no encontrado"}
