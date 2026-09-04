import os
from pathlib import Path

from flask import Flask


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-lifpool"),
        DATABASE=str(Path(app.instance_path) / "lifpool.sqlite"),
    )
    if test_config:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    from . import db

    db.init_app(app)

    from .views import clientes, piscinas, agenda, tecnico, cobros, reportes, home

    app.register_blueprint(home.bp)
    app.register_blueprint(clientes.bp)
    app.register_blueprint(piscinas.bp)
    app.register_blueprint(agenda.bp)
    app.register_blueprint(tecnico.bp)
    app.register_blueprint(cobros.bp)
    app.register_blueprint(reportes.bp)

    @app.template_filter("clp")
    def clp(value):
        try:
            return "$" + f"{int(value):,}".replace(",", ".")
        except (TypeError, ValueError):
            return "$0"

    return app
