TASK = {"title": "Write report", "description": "", "status": "todo", "due_date": ""}


def test_mark_done(sign_in):
    user = sign_in()
    user.post("/tasks/new", data=TASK)
    assert b"Mark done" in user.get("/").data
    page = user.post("/tasks/1/done", follow_redirects=True).data
    assert b"Task marked as done." in page and b"Mark done" not in page


def test_cannot_mark_another_users_task(sign_in):
    owner, other = sign_in("owner"), sign_in("other")
    owner.post("/tasks/new", data=TASK)
    assert other.post("/tasks/1/done").status_code == 404
    assert b"Mark done" in owner.get("/").data
