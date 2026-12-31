import pytest


@pytest.mark.parametrize(
    ("due_date", "status", "is_overdue"),
    [
        ("2020-01-01", "todo", True),
        ("2020-01-01", "done", False),
        ("2999-01-01", "todo", False),
        ("", "todo", False),
    ],
)
def test_overdue_label(sign_in, due_date, status, is_overdue):
    user = sign_in()
    user.post(
        "/tasks/new",
        data={"title": "Pay bill", "description": "", "status": status, "due_date": due_date},
    )
    assert (b"Overdue" in user.get("/").data) is is_overdue
