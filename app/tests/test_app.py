import pytest

from app import app as flask_app


@pytest.fixture
def client():
    flask_app.config["TESTING"] = True
    with flask_app.test_client() as client:
        yield client


def test_health_returns_ok(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}


def test_index_renders(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"CI/CD Pipeline" in resp.data
    assert b"Live health checks" in resp.data


def test_index_shows_deployed_commit(client, monkeypatch):
    monkeypatch.setattr("app.GIT_SHA", "abc1234def")
    page = client.get("/").data
    assert b'data-commit="abc1234def"' in page
    assert b"<code>abc1234</code>" in page


def test_dashboard_links_to_the_game(client):
    assert b'href="/play">Play SAM-GP</a>' in client.get("/").data


def test_play_serves_the_game(client):
    for path in ("/play", "/play/"):
        resp = client.get(path)
        assert resp.status_code == 200
        assert resp.mimetype == "text/html"
        assert b"<title>SAM-GP" in resp.data


def test_info_has_version_fields(client):
    data = client.get("/api/info").get_json()
    for key in ("version", "commit", "hostname", "started_at"):
        assert key in data


def test_unknown_route_is_404(client):
    assert client.get("/does-not-exist").status_code == 404
