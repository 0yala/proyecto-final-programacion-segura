"""API interna de la plataforma.

Por ahora solo expone /salud para que Docker sepa que el servicio está
vivo. Los módulos de autenticación (3.2), casos STRIDE (3.3), recepción
(3.4) y reportes (3.8) se registran aquí como blueprints.
"""
import logging

from flask import Flask, jsonify

from .config import cargar_configuracion


def crear_app() -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(cargar_configuracion())

    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    @app.get("/salud")
    def salud():
        return jsonify(estado="ok", servicio="api")

    @app.errorhandler(404)
    def no_encontrado(_error):
        return jsonify(error="Recurso no encontrado"), 404

    @app.errorhandler(413)
    def demasiado_grande(_error):
        return jsonify(error="El archivo supera el tamaño permitido"), 413

    @app.errorhandler(500)
    def error_interno(_error):
        # Nunca se devuelve el detalle de la excepción al cliente.
        app.logger.exception("Error interno")
        return jsonify(error="Error interno del servidor"), 500

    return app
