import pytest

from app.db import get_db

TASK = {"title": "Write report", "description": "Draft", "status": "todo", "due_date": "2027-01-15"}


@pytest.fixture
def rows(app):
    """Return a function that reads rows straight from the database."""

    def _rows(query):
        with app.app_context():
            return [tuple(row) for row in get_db().execute(query)]

    return _rows


def add_category(user, name="Work"):
    response = user.post("/categories/new", data={"name": name})
    assert response.headers["Location"] == "/categories/"


def test_categories_need_sign_in(client):
    for path in ("/categories/", "/categories/new", "/categories/1/edit"):
        assert client.get(path).headers["Location"] == "/login"
    for path in ("/categories/new", "/categories/1/edit", "/categories/1/delete"):
        assert client.post(path, data={"name": "Work"}).headers["Location"] == "/login"


def test_navigation_links_to_categories_when_signed_in(client, sign_in):
    link = b'href="/categories/"'
    assert link in sign_in().get("/").data
    assert link not in client.get("/login").data


def test_create_rename_and_delete(sign_in):
    user = sign_in()
    assert b"created any categories yet" in user.get("/categories/").data

    page = user.post("/categories/new", data={"name": "  Work  "}, follow_redirects=True).data
    assert b"<td>Work</td>" in page and b"message success" in page
    assert b'value="Work"' in user.get("/categories/1/edit").data

    page = user.post("/categories/1/edit", data={"name": "Study"}, follow_redirects=True).data
    assert b"<td>Study</td>" in page and b"<td>Work</td>" not in page

    page = user.post("/categories/1/delete", follow_redirects=True).data
    assert b"created any categories yet" in page


def test_categories_are_listed_by_name(sign_in):
    user = sign_in()
    for name in ("work", "Admin", "Study"):
        add_category(user, name)
    page = user.get("/categories/").data
    names = [b"<td>Admin</td>", b"<td>Study</td>", b"<td>work</td>"]
    positions = [page.index(name) for name in names]
    assert positions == sorted(positions)


@pytest.mark.parametrize("path", ["/categories/new", "/categories/1/edit"])
@pytest.mark.parametrize(
    ("data", "message"),
    [
        ({}, b"name is required"),
        ({"name": "   "}, b"name is required"),
        ({"name": "x" * 51}, b"50 characters or fewer"),
        ({"name": "STUDY"}, b"already exists"),
    ],
)
def test_bad_names_are_not_saved(sign_in, rows, path, data, message):
    user = sign_in()
    add_category(user, "Work")
    add_category(user, "Study")
    page = user.post(path, data=data).data
    assert message in page and b"message error" in page
    assert f'value="{data.get("name", "").strip()}"'.encode() in page
    assert rows("SELECT name FROM categories ORDER BY id") == [("Work",), ("Study",)]


def test_longest_name_and_change_of_case_are_accepted(sign_in, rows):
    user = sign_in()
    add_category(user, "x" * 50)
    assert user.post("/categories/1/edit", data={"name": "X" * 50}).status_code == 302
    assert rows("SELECT name FROM categories") == [("X" * 50,)]


def test_users_can_use_the_same_name(sign_in, rows):
    add_category(sign_in("owner"))
    add_category(sign_in("other"))
    assert rows("SELECT user_id, name FROM categories ORDER BY id") == [(1, "Work"), (2, "Work")]


def test_users_cannot_reach_each_others_categories(sign_in, rows):
    owner, other = sign_in("owner"), sign_in("other")
    add_category(owner)
    owner.post("/tasks/new", data={**TASK, "category_id": "1"})
    assert b"<td>Work</td>" not in other.get("/categories/").data
    assert b"Work</option>" not in other.get("/tasks/new").data
    assert other.get("/categories/1/edit").status_code == 404
    assert other.post("/categories/1/edit", data={"name": "Mine"}).status_code == 404
    assert other.post("/categories/1/delete").status_code == 404
    assert rows("SELECT name FROM categories") == [("Work",)]
    assert rows("SELECT category_id FROM tasks") == [(1,)]


def test_missing_category_is_not_found(sign_in):
    user = sign_in()
    assert user.get("/categories/99/edit").status_code == 404
    assert user.post("/categories/99/edit", data={"name": "Work"}).status_code == 404
    assert user.post("/categories/99/delete").status_code == 404


def test_delete_needs_post(sign_in, rows):
    user = sign_in()
    add_category(user)
    assert user.get("/categories/1/delete").status_code == 405
    assert rows("SELECT name FROM categories") == [("Work",)]


def test_assign_change_and_clear_a_task_category(sign_in, rows):
    user = sign_in()
    add_category(user, "Work")
    add_category(user, "Study")

    page = user.post("/tasks/new", data={**TASK, "category_id": "1"}, follow_redirects=True).data
    assert b"<td>Work</td>" in page
    assert b'<option value="1" selected>Work' in user.get("/tasks/1/edit").data

    page = user.post("/tasks/1/edit", data={**TASK, "category_id": "2"}, follow_redirects=True).data
    assert b"<td>Study</td>" in page and b"<td>Work</td>" not in page

    page = user.post("/tasks/1/edit", data={**TASK, "category_id": ""}, follow_redirects=True).data
    assert b"<td>None</td>" in page
    assert rows("SELECT category_id FROM tasks") == [(None,)]


def test_task_without_a_category_is_listed(sign_in, rows):
    user = sign_in()
    page = user.post("/tasks/new", data=TASK, follow_redirects=True).data
    assert b"Write report" in page and b"<td>None</td>" in page
    assert rows("SELECT category_id FROM tasks") == [(None,)]


def test_renamed_category_shows_in_the_task_list(sign_in):
    user = sign_in()
    add_category(user)
    user.post("/tasks/new", data={**TASK, "category_id": "1"})
    user.post("/categories/1/edit", data={"name": "Office"})
    page = user.get("/").data
    assert b"<td>Office</td>" in page and b"<td>Work</td>" not in page


# Category 1 belongs to the user and category 2 to somebody else.
@pytest.mark.parametrize("category_id", ["2", "99", "-1", "abc", "1 OR 1=1"])
def test_tasks_only_accept_the_users_own_categories(sign_in, rows, category_id):
    user, other = sign_in("owner"), sign_in("other")
    add_category(user, "Work")
    add_category(other, "Private")
    bad_task = {**TASK, "title": "Changed", "category_id": category_id}

    assert b"Choose a category from the list." in user.post("/tasks/new", data=bad_task).data
    assert rows("SELECT * FROM tasks") == []

    user.post("/tasks/new", data={**TASK, "category_id": "1"})
    page = user.post("/tasks/1/edit", data=bad_task).data
    assert b"Choose a category from the list." in page and b"Private" not in page
    assert rows("SELECT title, category_id FROM tasks") == [("Write report", 1)]


def test_task_form_keeps_the_category_after_an_error(sign_in):
    user = sign_in()
    add_category(user)
    page = user.post("/tasks/new", data={**TASK, "title": "", "category_id": "1"}).data
    assert b'<option value="1" selected>Work' in page


def test_deleting_a_category_keeps_its_tasks(sign_in, rows):
    user = sign_in()
    add_category(user, "Work")
    add_category(user, "Study")
    for title, category_id in (("First", "1"), ("Second", "1"), ("Third", "2")):
        user.post("/tasks/new", data={**TASK, "title": title, "category_id": category_id})

    assert user.post("/categories/1/delete").headers["Location"] == "/categories/"
    assert rows("SELECT title, category_id FROM tasks ORDER BY id") == [
        ("First", None),
        ("Second", None),
        ("Third", 2),
    ]
    assert rows("SELECT name FROM categories") == [("Study",)]
    page = user.get("/").data
    assert b"First" in page and b"Second" in page and b"Third" in page


def test_category_forms_need_a_csrf_token(app, sign_in, rows):
    user = sign_in()
    add_category(user)
    app.config["CSRF_ENABLED"] = True
    for path in ("/categories/new", "/categories/1/edit", "/categories/1/delete"):
        assert user.post(path, data={"name": "Study"}).status_code == 400
    assert rows("SELECT name FROM categories") == [("Work",)]

    user.get("/categories/")
    with user.session_transaction() as session:
        token = session["csrf_token"]
    response = user.post("/categories/1/edit", data={"name": "Study", "csrf_token": token})
    assert response.status_code == 302


def test_category_names_are_escaped(sign_in):
    user = sign_in()
    add_category(user, "<script>alert(1)</script>")
    user.post("/tasks/new", data={**TASK, "category_id": "1"})
    for path in ("/", "/categories/", "/categories/1/edit", "/tasks/1/edit"):
        page = user.get(path).data
        assert b"<script>alert(1)" not in page and b"&lt;script&gt;" in page


def test_task_form_explains_how_to_add_the_first_category(sign_in):
    user = sign_in()
    hint = b"You have no categories yet."
    user.post("/tasks/new", data=TASK)
    for path in ("/tasks/new", "/tasks/1/edit"):
        page = user.get(path).data
        assert hint in page and b'href="/categories/new"' in page
    add_category(user)
    for path in ("/tasks/new", "/tasks/1/edit"):
        assert hint not in user.get(path).data
