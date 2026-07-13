import jwt

from tests.conftest import USER_EMAIL, USER_PASSWORD


def test_register_returns_the_user_without_the_password(anon_client):
    r = anon_client.post(
        "/auth/register",
        json={"email": "new@example.com", "password": "a-good-password"},
    )
    assert r.status_code == 201
    body = r.json()
    assert body["email"] == "new@example.com"
    # The hash must never leave the server.
    assert "password" not in body
    assert "hashed_password" not in body


def test_password_is_stored_hashed_not_plaintext(anon_client, db_engine):
    from sqlalchemy import text

    anon_client.post(
        "/auth/register",
        json={"email": "hash@example.com", "password": "a-good-password"},
    )
    with db_engine.connect() as conn:
        stored = conn.execute(
            text("select hashed_password from users where email = 'hash@example.com'")
        ).scalar_one()

    assert stored != "a-good-password"
    assert stored.startswith("$2b$"), "should be a bcrypt hash"


def test_duplicate_email_is_rejected(anon_client):
    payload = {"email": "dupe@example.com", "password": "a-good-password"}
    assert anon_client.post("/auth/register", json=payload).status_code == 201
    r = anon_client.post("/auth/register", json=payload)
    assert r.status_code == 409


def test_short_password_is_rejected(anon_client):
    r = anon_client.post(
        "/auth/register",
        json={"email": "short@example.com", "password": "abc"},
    )
    assert r.status_code == 422


def test_invalid_email_is_rejected(anon_client):
    r = anon_client.post(
        "/auth/register",
        json={"email": "not-an-email", "password": "a-good-password"},
    )
    assert r.status_code == 422


def test_login_returns_a_bearer_token(token):
    assert isinstance(token, str) and token.count(".") == 2


def test_login_with_wrong_password_is_rejected(anon_client, token):
    r = anon_client.post(
        "/auth/login",
        data={"username": USER_EMAIL, "password": "wrong"},
    )
    assert r.status_code == 401


def test_login_with_unknown_email_is_rejected(anon_client):
    r = anon_client.post(
        "/auth/login",
        data={"username": "nobody@example.com", "password": USER_PASSWORD},
    )
    assert r.status_code == 401
    # Same message as a wrong password, so accounts cannot be enumerated.
    assert r.json()["detail"] == "Incorrect email or password"


def test_me_returns_the_logged_in_user(client):
    r = client.get("/auth/me")
    assert r.status_code == 200
    assert r.json()["email"] == USER_EMAIL


def test_me_requires_a_token(anon_client):
    assert anon_client.get("/auth/me").status_code == 401


def test_a_garbage_token_is_rejected(anon_client):
    r = anon_client.get("/auth/me", headers={"Authorization": "Bearer not.a.token"})
    assert r.status_code == 401


def test_a_token_signed_with_the_wrong_secret_is_rejected(anon_client):
    forged = jwt.encode({"sub": "1"}, "not-the-server-secret", algorithm="HS256")
    r = anon_client.get("/auth/me", headers={"Authorization": f"Bearer {forged}"})
    assert r.status_code == 401


def test_an_expired_token_is_rejected(anon_client, token):
    from datetime import datetime, timedelta, timezone

    past = datetime.now(timezone.utc) - timedelta(hours=2)
    expired = jwt.encode(
        {"sub": "1", "iat": past, "exp": past + timedelta(minutes=1)},
        "test-secret-not-used-anywhere-real",
        algorithm="HS256",
    )
    r = anon_client.get("/auth/me", headers={"Authorization": f"Bearer {expired}"})
    assert r.status_code == 401
