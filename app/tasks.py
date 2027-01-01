"""Tasks module: list, create, edit and delete a user's own tasks."""

from datetime import date

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from .auth import login_required
from .db import get_db

bp = Blueprint("tasks", __name__)

STATUSES = {"todo": "To do", "doing": "In progress", "done": "Done"}


def get_task(task_id):
    """Return the task only if it belongs to the signed-in user."""
    task = (
        get_db()
        .execute("SELECT * FROM tasks WHERE id = ? AND user_id = ?", (task_id, g.user["id"]))
        .fetchone()
    )
    if task is None:
        abort(404)
    return task


def get_categories():
    """Return the signed-in user's categories, for the task form."""
    return (
        get_db()
        .execute("SELECT id, name FROM categories WHERE user_id = ? ORDER BY name", (g.user["id"],))
        .fetchall()
    )


def read_form(categories):
    """Return the submitted values and an error message (or None)."""
    values = {
        name: request.form.get(name, "").strip()
        for name in ("title", "description", "status", "due_date")
    }
    # Only the user's own categories are accepted. No category is saved as NULL.
    category_ids = {str(category["id"]): category["id"] for category in categories}
    chosen = request.form.get("category_id", "").strip()
    values["category_id"] = category_ids.get(chosen)
    error = None
    if not 1 <= len(values["title"]) <= 100:
        error = "Enter a title with up to 100 characters."
    elif len(values["description"]) > 1000:
        error = "Keep the description under 1000 characters."
    elif values["status"] not in STATUSES:
        error = "Choose a status from the list."
    elif chosen and chosen not in category_ids:
        error = "Choose a category from the list."
    elif values["due_date"]:
        try:
            values["due_date"] = date.fromisoformat(values["due_date"]).isoformat()
        except ValueError:
            error = "Enter a valid due date."
    return values, error


@bp.get("/")
@login_required
def index():
    tasks = (
        get_db()
        .execute(
            "SELECT tasks.*, categories.name AS category_name FROM tasks"
            " LEFT JOIN categories ON categories.id = tasks.category_id"
            " AND categories.user_id = tasks.user_id"
            " WHERE tasks.user_id = ?"
            " ORDER BY status = 'done', due_date IS NULL OR due_date = '', due_date, tasks.id DESC",
            (g.user["id"],),
        )
        .fetchall()
    )
    return render_template(
        "tasks/index.html", tasks=tasks, statuses=STATUSES, today=date.today().isoformat()
    )


@bp.route("/tasks/new", methods=("GET", "POST"))
@login_required
def create():
    values = {"title": "", "description": "", "status": "todo", "due_date": "", "category_id": None}
    categories = get_categories()
    if request.method == "POST":
        values, error = read_form(categories)
        if error is None:
            with get_db() as db:
                db.execute(
                    "INSERT INTO tasks (user_id, category_id, title, description, status, due_date)"
                    " VALUES (:user_id, :category_id, :title, :description, :status, :due_date)",
                    {**values, "user_id": g.user["id"]},
                )
            flash("Task created.", "success")
            return redirect(url_for("tasks.index"))
        flash(error, "error")
    return render_template(
        "tasks/form.html",
        task=values,
        statuses=STATUSES,
        categories=categories,
        heading="New task",
    )


@bp.route("/tasks/<int:task_id>/edit", methods=("GET", "POST"))
@login_required
def edit(task_id):
    values = get_task(task_id)
    categories = get_categories()
    if request.method == "POST":
        values, error = read_form(categories)
        if error is None:
            with get_db() as db:
                db.execute(
                    "UPDATE tasks SET title = :title, description = :description,"
                    " status = :status, due_date = :due_date, category_id = :category_id"
                    " WHERE id = :id AND user_id = :user_id",
                    {**values, "id": task_id, "user_id": g.user["id"]},
                )
            flash("Task updated.", "success")
            return redirect(url_for("tasks.index"))
        flash(error, "error")
    return render_template(
        "tasks/form.html",
        task=values,
        statuses=STATUSES,
        categories=categories,
        heading="Edit task",
    )


@bp.post("/tasks/<int:task_id>/done")
@login_required
def mark_done(task_id):
    get_task(task_id)
    with get_db() as db:
        db.execute(
            "UPDATE tasks SET status = 'done' WHERE id = ? AND user_id = ?", (task_id, g.user["id"])
        )
    flash("Task marked as done.", "success")
    return redirect(url_for("tasks.index"))


@bp.post("/tasks/<int:task_id>/delete")
@login_required
def delete(task_id):
    get_task(task_id)
    with get_db() as db:
        db.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, g.user["id"]))
    flash("Task deleted.", "success")
    return redirect(url_for("tasks.index"))
