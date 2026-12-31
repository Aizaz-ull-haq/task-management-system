"""CSRF protection: every form must send back the secret stored in the session."""

import secrets

from flask import abort, current_app, request, session


def csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)
    return session["csrf_token"]


def check_csrf():
    if request.method != "POST" or not current_app.config.get("CSRF_ENABLED", True):
        return
    expected = session.get("csrf_token", "")
    if not expected or not secrets.compare_digest(
        expected.encode(), request.form.get("csrf_token", "").encode()
    ):
        abort(400, "The form expired. Go back, refresh the page and try again.")


def init_app(app):
    app.before_request(check_csrf)
    app.jinja_env.globals["csrf_token"] = csrf_token
