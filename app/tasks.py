"""Tasks module: list, create, edit and delete a user's own tasks."""

from datetime import date

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from .auth import login_required
from .db import get_db

bp = Blueprint("tasks", __name__)

STATUSES = {"todo": "To do", "doing": "In progress", "done": "Done"}
MAX_SEARCH = 100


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


def like_pattern(word):
    """Return a LIKE pattern that finds the word anywhere, treating % and _ as normal text."""
    for special in ("\\", "%", "_"):
        word = word.replace(special, "\\" + special)
    return f"%{word}%"


@bp.get("/")
@login_required
def index():
    search = request.args.get("q", "").strip()[:MAX_SEARCH]
    status = request.args.get("status", "")
    if status not in STATUSES:
        status = ""  # Unknown or missing: show every status.

    # Only fixed text goes into the SQL. User values are always passed as parameters.
    where = "tasks.user_id = ?"
    params = [g.user["id"]]
    if status:
        where += " AND status = ?"
        params.append(status)
    for word in search.split():
        # Every word must be in the title or the description. The brackets keep OR inside AND.
        where += r" AND (title LIKE ? ESCAPE '\' OR description LIKE ? ESCAPE '\')"
        params += [like_pattern(word)] * 2

    tasks = (
        get_db()
        .execute(
            "SELECT tasks.*, categories.name AS category_name FROM tasks"
            " LEFT JOIN categories ON categories.id = tasks.category_id"
            " AND categories.user_id = tasks.user_id"
            f" WHERE {where}"
            " ORDER BY status = 'done', due_date IS NULL OR due_date = '', due_date, tasks.id DESC",
            params,
        )
        .fetchall()
    )
    return render_template(
        "tasks/index.html",
        tasks=tasks,
        statuses=STATUSES,
        status=status,
        search=search,
        max_search=MAX_SEARCH,
        today=date.today().isoformat(),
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
