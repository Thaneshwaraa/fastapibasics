from tests.conftest import register


def test_register_and_login(client):
    register(client)
    r = client.post("/auth/login", json={"username": "alice", "password": "password123"})
    assert r.status_code == 200
    assert r.json()["token_type"] == "bearer"


def test_register_duplicate_username(client):
    register(client)
    r = client.post("/auth/register", json={"username": "alice", "password": "password123"})
    assert r.status_code == 409


def test_register_validation(client):
    assert client.post("/auth/register", json={"username": "ab", "password": "password123"}).status_code == 422
    assert client.post("/auth/register", json={"username": "alice", "password": "short"}).status_code == 422


def test_login_wrong_password(client):
    register(client)
    r = client.post("/auth/login", json={"username": "alice", "password": "wrongpass1"})
    assert r.status_code == 401


def test_login_unknown_user(client):
    r = client.post("/auth/login", json={"username": "nobody", "password": "password123"})
    assert r.status_code == 401


def test_refresh_rotates_token(client):
    tokens = register(client)
    r = client.post("/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert r.status_code == 200
    assert r.json()["refresh_token"] != tokens["refresh_token"]
    # old refresh token is single-use
    r = client.post("/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert r.status_code == 401


def test_refresh_rejects_access_token(client):
    tokens = register(client)
    r = client.post("/auth/refresh", json={"refresh_token": tokens["access_token"]})
    assert r.status_code == 401


def test_logout_revokes_refresh_token(client):
    tokens = register(client)
    r = client.post("/auth/logout", json={"refresh_token": tokens["refresh_token"]})
    assert r.status_code == 204
    r = client.post("/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert r.status_code == 401


def test_games_require_auth(client):
    assert client.get("/games/").status_code == 401
    assert client.get("/games/", headers={"Authorization": "Bearer garbage"}).status_code == 401
