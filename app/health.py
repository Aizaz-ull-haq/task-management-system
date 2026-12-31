"""Health check used by Docker, both pipelines and Azure."""

import sqlite3

from flask import Blueprint, current_app, jsonify

from .db import get_db

bp = Blueprint("health", __name__)


@bp.get("/health")
def health():
    version = current_app.config["APP_VERSION"]
    try:
        get_db().execute("SELECT COUNT(*) FROM users").fetchone()
    except sqlite3.Error:
        current_app.logger.exception("Health check: the database is not working")
        return jsonify(status="error", version=version, database="error"), 503
    return jsonify(status="ok", version=version, database="ok")
