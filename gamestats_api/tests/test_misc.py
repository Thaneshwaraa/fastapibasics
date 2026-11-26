from app.utilis.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)


def test_root_and_health(client):
    assert client.get("/").json()["status"] == "Running"
    assert client.get("/health").json() == {"status": "healthy"}


def test_password_hashing():
    h = hash_password("secret123")
    assert h != "secret123"
    assert verify_password("secret123", h)
    assert not verify_password("nope", h)


def test_token_types_are_not_interchangeable():
    access = create_access_token("alice")
    refresh, jti, _ = create_refresh_token("alice")
    assert decode_token(access, "access")["sub"] == "alice"
    assert decode_token(access, "refresh") is None
    assert decode_token(refresh, "refresh")["jti"] == jti
    assert decode_token(refresh, "access") is None
    assert decode_token("garbage", "access") is None
