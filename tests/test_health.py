import sqlite3


def test_health_shows_status_and_version(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json == {"status": "ok", "version": "test-version", "database": "ok"}


def test_health_fails_when_database_is_broken(app, client):
    connection = sqlite3.connect(app.config["DATABASE"])
    connection.execute("DROP TABLE users")
    connection.close()
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json["status"] == "error"


def test_footer_shows_version_and_pipeline(app, client):
    app.config["APP_VERSION"] = "0123456789abcdef-jenkins"
    assert b"Version 0123456, released by jenkins" in client.get("/login").data
