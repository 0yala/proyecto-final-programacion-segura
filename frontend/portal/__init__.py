"""Portal web de la plataforma.

Por ahora muestra la página de inicio y expone /salud para Docker. Los
módulos de acceso (3.1.1), catálogo (3.1.2), envío (3.1.3) y consola de
supervisión (3.1.4) se registran aquí como blueprints.
"""
import logging
import os

from flask import Flask, jsonify, render_template
from flask_wtf.csrf import CSRFProtect
from werkzeug.middleware.proxy_fix import ProxyFix

from .config import cargar_configuracion

csrf = CSRFProtect()

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def crear_app() -> Flask:
    app = Flask(
        __name__,
        template_folder=os.path.join(_BASE, "templates"),
        static_folder=os.path.join(_BASE, "static"),
    )
    app.config.from_mapping(cargar_configuracion())

    # Confía solo en la cabecera de un proxy (Nginx) para la IP y el esquema.
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)
    csrf.init_app(app)

    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    @app.get("/")
    def inicio():
        return render_template("inicio.html")

    @app.get("/salud")
    def salud():
        return jsonify(estado="ok", servicio="portal")

    @app.errorhandler(404)
    def no_encontrado(_error):
        return render_template("error.html", codigo=404,
                               mensaje="La página no existe."), 404

    @app.errorhandler(500)
    def error_interno(_error):
        app.logger.exception("Error interno")
        return render_template("error.html", codigo=500,
                               mensaje="Ocurrió un error. Intenta de nuevo."), 500

    return app
