import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    return create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-only",
            "DATABASE": str(tmp_path / "test.db"),
            "APP_VERSION": "test-version",
            "CSRF_ENABLED": False,
        }
    )


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sign_in(app):
    """Return a function that registers a user and gives back their signed-in client."""

    def _sign_in(username="aizaz", password="correct-horse"):
        user_client = app.test_client()
        details = {"username": username, "password": password}
        user_client.post("/register", data=details)
        assert user_client.post("/login", data=details).status_code == 302
        return user_client

    return _sign_in
