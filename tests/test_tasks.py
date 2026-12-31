import pytest

TASK = {"title": "Write report", "description": "Draft", "status": "todo", "due_date": "2027-01-15"}


def test_tasks_need_sign_in(client):
    for path in ("/", "/tasks/new", "/tasks/1/edit"):
        assert client.get(path).headers["Location"] == "/login"
    assert client.post("/tasks/1/delete").headers["Location"] == "/login"


def test_create_edit_and_delete(sign_in):
    user = sign_in()
    assert b"Write report" in user.post("/tasks/new", data=TASK, follow_redirects=True).data

    changed = {**TASK, "title": "Send report", "status": "done"}
    page = user.post("/tasks/1/edit", data=changed, follow_redirects=True).data
    assert b"Send report" in page and b"Write report" not in page

    assert b"no tasks yet" in user.post("/tasks/1/delete", follow_redirects=True).data


@pytest.mark.parametrize(
    "bad_value",
    [{"title": " "}, {"title": "x" * 101}, {"status": "later"}, {"due_date": "tomorrow"}],
)
def test_bad_values_are_not_saved(sign_in, bad_value):
    user = sign_in()
    user.post("/tasks/new", data={**TASK, **bad_value})
    assert b"no tasks yet" in user.get("/").data


def test_users_cannot_reach_each_others_tasks(sign_in):
    owner, other = sign_in("owner"), sign_in("other")
    owner.post("/tasks/new", data=TASK)
    assert b"Write report" not in other.get("/").data
    assert other.get("/tasks/1/edit").status_code == 404
    assert other.post("/tasks/1/edit", data=TASK).status_code == 404
    assert other.post("/tasks/1/delete").status_code == 404
    assert b"Write report" in owner.get("/").data


def test_text_is_escaped(sign_in):
    user = sign_in()
    user.post("/tasks/new", data={**TASK, "title": "<script>alert(1)</script>"})
    assert b"<script>alert(1)" not in user.get("/").data


def test_list_shows_how_many_tasks_there_are(sign_in):
    user = sign_in()
    assert b"My tasks (0)" in user.get("/").data
    user.post("/tasks/new", data=TASK)
    assert b"My tasks (1)" in user.get("/").data
