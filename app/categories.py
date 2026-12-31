"""Category management routes."""

import sqlite3

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from .auth import login_required
from .db import get_db

bp = Blueprint("categories", __name__, url_prefix="/categories")


def get_category(category_id):
    """Get a category belonging to the signed-in user."""
    category = (
        get_db()
        .execute(
            "SELECT * FROM categories WHERE id = ? AND user_id = ?",
            (category_id, g.user["id"]),
        )
        .fetchone()
    )

    if category is None:
        abort(404)

    return category


@bp.route("/")
@login_required
def index():
    """Display categories belonging to the signed-in user."""
    categories = (
        get_db()
        .execute(
            "SELECT * FROM categories WHERE user_id = ? ORDER BY name",
            (g.user["id"],),
        )
        .fetchall()
    )

    return render_template("categories/index.html", categories=categories)


@bp.route("/new", methods=("GET", "POST"))
@login_required
def create():
    """Create a category for the signed-in user."""
    name = ""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        error = None

        if not name:
            error = "Category name is required."
        elif len(name) > 50:
            error = "Category name must be 50 characters or fewer."

        if error is None:
            try:
                get_db().execute(
                    "INSERT INTO categories (user_id, name) VALUES (?, ?)",
                    (g.user["id"], name),
                )
                get_db().commit()
            except sqlite3.IntegrityError:
                error = "A category with this name already exists."

        if error is None:
            flash("Category created successfully.", "success")
            return redirect(url_for("categories.index"))

        flash(error, "error")

    return render_template(
        "categories/form.html",
        heading="New Category",
        name=name,
    )


@bp.route("/<int:category_id>/edit", methods=("GET", "POST"))
@login_required
def edit(category_id):
    """Rename a category belonging to the signed-in user."""
    name = get_category(category_id)["name"]

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        error = None

        if not name:
            error = "Category name is required."
        elif len(name) > 50:
            error = "Category name must be 50 characters or fewer."

        if error is None:
            try:
                get_db().execute(
                    "UPDATE categories SET name = ? WHERE id = ? AND user_id = ?",
                    (name, category_id, g.user["id"]),
                )
                get_db().commit()
            except sqlite3.IntegrityError:
                error = "A category with this name already exists."

        if error is None:
            flash("Category updated successfully.", "success")
            return redirect(url_for("categories.index"))

        flash(error, "error")

    return render_template(
        "categories/form.html",
        heading="Edit Category",
        name=name,
    )


@bp.route("/<int:category_id>/delete", methods=("POST",))
@login_required
def delete(category_id):
    """Delete a category without deleting its tasks."""
    category = get_category(category_id)
    db = get_db()

    db.execute(
        "UPDATE tasks SET category_id = NULL WHERE category_id = ? AND user_id = ?",
        (category_id, g.user["id"]),
    )

    db.execute(
        "DELETE FROM categories WHERE id = ? AND user_id = ?",
        (category_id, g.user["id"]),
    )

    db.commit()

    flash(f"Category '{category['name']}' deleted successfully.", "success")
    return redirect(url_for("categories.index"))
