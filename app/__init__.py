"""Task Management System: application factory."""

import logging
import os
import secrets
from pathlib import Path

from flask import Flask

from . import auth, categories, csrf, db, health, tasks


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY"),
        DATABASE=os.environ.get("DATABASE_PATH", str(Path(app.instance_path) / "tasks.db")),
        APP_VERSION=os.environ.get("APP_VERSION", "dev"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        # Set to 1 on Azure, where the site uses HTTPS.
        SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE") == "1",
    )
    if test_config:
        app.config.update(test_config)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    app.logger.setLevel(logging.INFO)

    if not app.config["SECRET_KEY"]:
        app.logger.warning("SECRET_KEY is not set: using a temporary one, so sign-ins reset")
        app.config["SECRET_KEY"] = secrets.token_hex(32)

    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    csrf.init_app(app)
    app.register_blueprint(health.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(tasks.bp)
    app.register_blueprint(categories.bp)

    @app.context_processor
    def show_version():
        return {"app_version": app.config["APP_VERSION"][:7]}

    app.logger.info("Started version %s", app.config["APP_VERSION"])
    return app
