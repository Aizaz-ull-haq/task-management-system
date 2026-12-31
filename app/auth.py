"""Login module: register, sign in and sign out."""

import functools
import re
import sqlite3

from flask import Blueprint, current_app, flash, g, redirect, render_template, request, session
from flask import url_for as url
from werkzeug.security import check_password_hash, generate_password_hash

from .db import get_db

bp = Blueprint("auth", __name__)

# Checked when the username is unknown, so both failures take a similar time.
DUMMY_HASH = generate_password_hash("not-a-real-password")


def login_required(view):
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            return redirect(url("auth.login"))
        return view(*args, **kwargs)

    return wrapped


@bp.before_app_request
def load_user():
    g.user = None
    user_id = session.get("user_id")
    if user_id is not None:
        g.user = (
            get_db().execute("SELECT id, username FROM users WHERE id = ?", (user_id,)).fetchone()
        )


@bp.route("/register", methods=("GET", "POST"))
def register():
    username = request.form.get("username", "").strip()
    if request.method == "POST":
        password = request.form.get("password", "")
        if not re.fullmatch(r"[A-Za-z0-9_.-]{3,30}", username):
            flash("Use 3 to 30 letters, numbers, dots, dashes or underscores.", "error")
        elif not 8 <= len(password) <= 128:
            flash("Use a password with 8 to 128 characters.", "error")
        else:
            try:
                with get_db() as db:
                    db.execute(
                        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                        (username, generate_password_hash(password)),
                    )
            except sqlite3.IntegrityError:
                flash("That username is already taken.", "error")
            else:
                current_app.logger.info("New user registered")
                flash("Account created. You can sign in now.", "success")
                return redirect(url("auth.login"))
    return render_template("auth/form.html", mode="register", username=username)


@bp.route("/login", methods=("GET", "POST"))
def login():
    username = request.form.get("username", "").strip()
    if request.method == "POST":
        user = get_db().execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        password_hash = user["password_hash"] if user else DUMMY_HASH
        password_ok = check_password_hash(password_hash, request.form.get("password", ""))
        if user and password_ok:
            session.clear()
            session["user_id"] = user["id"]
            return redirect("/")
        current_app.logger.warning("Failed sign-in attempt")
        flash("Wrong username or password.", "error")
    return render_template("auth/form.html", mode="login", username=username)


@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url("auth.login"))
