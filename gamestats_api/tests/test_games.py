from tests.conftest import GAME


def create(client, headers, **overrides):
    r = client.post("/games/", json={**GAME, **overrides}, headers=headers)
    assert r.status_code == 201, r.text
    return r.json()


def test_create_game_defaults(client, auth_headers):
    g = create(client, auth_headers)
    assert g["id"] and g["title"] == "Hades"
    assert g["status"] == "backlog"
    assert g["hours_played"] == 0


def test_create_game_validation(client, auth_headers):
    r = client.post("/games/", json={**GAME, "rating": 11}, headers=auth_headers)
    assert r.status_code == 422
    r = client.post("/games/", json={"title": "x"}, headers=auth_headers)
    assert r.status_code == 422


def test_get_game_and_404(client, auth_headers):
    g = create(client, auth_headers)
    assert client.get(f"/games/{g['id']}", headers=auth_headers).json()["title"] == "Hades"
    assert client.get("/games/9999", headers=auth_headers).status_code == 404


def test_head_game(client, auth_headers):
    g = create(client, auth_headers)
    assert client.head(f"/games/{g['id']}", headers=auth_headers).status_code == 200
    assert client.head("/games/9999", headers=auth_headers).status_code == 404


def test_list_pagination(client, auth_headers):
    for i in range(5):
        create(client, auth_headers, title=f"Game {i}")
    r = client.get("/games/?skip=1&limit=2", headers=auth_headers)
    assert [g["title"] for g in r.json()] == ["Game 1", "Game 2"]
    assert client.get("/games/?limit=0", headers=auth_headers).status_code == 422


def test_search_case_insensitive(client, auth_headers):
    create(client, auth_headers, title="Hollow Knight")
    create(client, auth_headers, title="Celeste")
    r = client.get("/games/search?title=hollow", headers=auth_headers)
    assert [g["title"] for g in r.json()] == ["Hollow Knight"]


def test_filter(client, auth_headers):
    create(client, auth_headers, title="A", genre="RPG", platform="PC")
    create(client, auth_headers, title="B", genre="RPG", platform="PS5", status="playing")
    create(client, auth_headers, title="C", genre="Puzzle", platform="PC")
    titles = lambda q: sorted(g["title"] for g in client.get(f"/games/filter{q}", headers=auth_headers).json())
    assert titles("?genre=RPG") == ["A", "B"]
    assert titles("?platform=PC") == ["A", "C"]
    assert titles("?genre=RPG&status=playing") == ["B"]
    assert titles("") == ["A", "B", "C"]


def test_put_replaces_game(client, auth_headers):
    g = create(client, auth_headers, rating=8)
    new = {"title": "Hades II", "genre": "Roguelike", "platform": "PC"}
    r = client.put(f"/games/{g['id']}", json=new, headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["title"] == "Hades II"
    assert r.json()["rating"] is None  # PUT resets omitted fields


def test_patch_updates_only_given_fields(client, auth_headers):
    g = create(client, auth_headers, rating=8)
    r = client.patch(f"/games/{g['id']}", json={"status": "completed"}, headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["status"] == "completed"
    assert r.json()["rating"] == 8
    assert r.json()["title"] == "Hades"


def test_delete_game(client, auth_headers):
    g = create(client, auth_headers)
    assert client.delete(f"/games/{g['id']}", headers=auth_headers).status_code == 204
    assert client.get(f"/games/{g['id']}", headers=auth_headers).status_code == 404
    assert client.delete(f"/games/{g['id']}", headers=auth_headers).status_code == 404


def test_delete_all(client, auth_headers):
    create(client, auth_headers)
    create(client, auth_headers, title="Other")
    assert client.delete("/games/", headers=auth_headers).status_code == 204
    assert client.get("/games/", headers=auth_headers).json() == []


def test_users_cannot_see_or_modify_each_others_games(client, auth_headers, other_headers):
    g = create(client, auth_headers)
    gid = g["id"]
    assert client.get("/games/", headers=other_headers).json() == []
    assert client.get(f"/games/{gid}", headers=other_headers).status_code == 404
    assert client.patch(f"/games/{gid}", json={"title": "x"}, headers=other_headers).status_code == 404
    assert client.delete(f"/games/{gid}", headers=other_headers).status_code == 404
    # delete-all by bob must not touch alice's data
    client.delete("/games/", headers=other_headers)
    assert client.get(f"/games/{gid}", headers=auth_headers).status_code == 200
