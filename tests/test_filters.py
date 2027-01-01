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


@pytest.mark.parametrize(
    "search",
    ["report", "REPORT", "budget", "report budget", "budget report", "  report   budget  "],
)
def test_search_finds_words_in_title_or_description(user, search):
    add_task(user, "Send report", description="Include the budget")
    page = user.get("/", query_string={"q": search}).data
    assert b"My tasks (1)" in page and b"Send report" in page


def test_search_needs_every_word(user):
    add_task(user, "Send report", description="Include the budget")
    assert b"My tasks (0)" in user.get("/?q=report+milk").data


def test_blank_search_shows_every_task(user):
    assert b"My tasks (3)" in user.get("/?q=+++").data


@pytest.mark.parametrize(
    ("search", "title"), [("%", b"Reach 100%"), ("_", b"Fix read_form"), ("\\", b"Open C:\\temp")]
)
def test_special_characters_are_normal_text(user, search, title):
    for name in ("Reach 100%", "Fix read_form", "Open C:\\temp"):
        add_task(user, name)
    page = user.get("/", query_string={"q": search}).data
    assert b"My tasks (1)" in page and title in page


def test_search_and_status_work_together(user):
    add_task(user, "Buy bread", "done")
    page = user.get("/?q=buy&status=done").data
    assert b"My tasks (1)" in page and b"Buy bread" in page
    assert b'value="buy"' in page
    assert b'<option value="done" selected>' in page


def test_search_text_is_escaped(user):
    page = user.get("/", query_string={"q": '"><script>alert(1)</script>'}).data
    assert b"<script>alert(1)" not in page


def test_very_long_search_is_shortened(user):
    assert user.get("/", query_string={"q": "a " * 5000}).status_code == 200


@pytest.mark.parametrize("search", ["plan", "hidden", "' OR 1=1 --"])
def test_search_only_shows_own_tasks(user, sign_in, search):
    add_task(sign_in("other"), "Secret plan", description="hidden")
    for status in ("", "todo"):
        page = user.get("/", query_string={"q": search, "status": status}).data
        assert b"My tasks (0)" in page and b"Secret plan" not in page


@pytest.mark.parametrize("query", ["q=holiday", "q=milk&status=done"])
def test_message_when_nothing_matches(user, query):
    page = user.get(f"/?{query}").data
    assert b"No tasks match" in page and b"no tasks yet" not in page


def test_message_when_no_task_has_the_status(sign_in):
    user = sign_in()
    add_task(user, "Buy milk", "todo")
    page = user.get("/?status=done").data
    assert b"No tasks match" in page and b"no tasks yet" not in page


def test_message_for_a_new_user_is_unchanged(sign_in):
    page = sign_in().get("/").data
    assert b"no tasks yet" in page and b"No tasks match" not in page
