from app.db import get_db

DETAILS = {"username": "aizaz", "password": "correct-horse"}


def test_register_sign_in_and_sign_out(client):
    assert client.post("/register", data=DETAILS).headers["Location"] == "/login"
    assert client.post("/login", data=DETAILS).headers["Location"] == "/"
    with client.session_transaction() as session:
        assert "user_id" in session
    client.post("/logout")
    with client.session_transaction() as session:
        assert "user_id" not in session


def test_password_is_stored_as_a_hash(app, client):
    client.post("/register", data=DETAILS)
    with app.app_context():
        saved = get_db().execute("SELECT password_hash FROM users").fetchone()[0]
    assert DETAILS["password"] not in saved


def test_wrong_password_and_unknown_user_look_the_same(client):
    client.post("/register", data=DETAILS)
    for details in ({**DETAILS, "password": "wrong"}, {**DETAILS, "username": "nobody"}):
        assert b"Wrong username or password." in client.post("/login", data=details).data


def test_bad_or_duplicate_details_are_rejected(client):
    client.post("/register", data=DETAILS)
    assert b"already taken" in client.post("/register", data=DETAILS).data
    assert (
        b"8 to 128"
        in client.post("/register", data={"username": "faizan", "password": "short"}).data
    )
    assert (
        b"3 to 30"
        in client.post("/register", data={"username": "<b>", "password": "correct-horse"}).data
    )


def test_forms_need_a_csrf_token(app, client):
    app.config["CSRF_ENABLED"] = True
    assert client.post("/register", data=DETAILS).status_code == 400
    client.get("/register")
    with client.session_transaction() as session:
        token = session["csrf_token"]
    assert client.post("/register", data={**DETAILS, "csrf_token": token}).status_code == 302
