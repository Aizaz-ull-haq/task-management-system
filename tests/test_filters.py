import pytest


def add_task(user, title, status="todo", description=""):
    user.post(
        "/tasks/new",
        data={"title": title, "description": description, "status": status, "due_date": ""},
    )


@pytest.fixture
def user(sign_in):
    """A signed-in user with one task in each status."""
    user = sign_in()
    add_task(user, "Buy milk", "todo")
    add_task(user, "Write essay", "doing")
    add_task(user, "Pay rent", "done")
    return user


@pytest.mark.parametrize(
    ("status", "expected"),
    [("todo", b"Buy milk"), ("doing", b"Write essay"), ("done", b"Pay rent")],
)
def test_status_filter_shows_only_that_status(user, status, expected):
    page = user.get("/", query_string={"status": status}).data
    assert b"My tasks (1)" in page
    assert expected in page


@pytest.mark.parametrize("status", ["", "later", "' OR 1=1 --"])
def test_empty_or_unknown_status_shows_every_task(user, status):
    page = user.get("/", query_string={"status": status})
    assert page.status_code == 200
    assert b"My tasks (3)" in page.data


def test_chosen_status_stays_selected(user):
    page = user.get("/?status=doing").data
    assert b'<option value="doing" selected>' in page
    assert page.count(b"selected") == 1


def test_status_filter_only_shows_own_tasks(user, sign_in):
    other = sign_in("other")
    add_task(other, "Secret plan", "todo")
    page = user.get("/?status=todo").data
    assert b"Buy milk" in page and b"Secret plan" not in page
