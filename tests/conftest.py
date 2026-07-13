import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

USER_EMAIL = "test@example.com"
USER_PASSWORD = "correct-horse-battery"


@pytest.fixture(autouse=True)
def jwt_secret(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-secret-not-used-anywhere-real")


@pytest.fixture
def db_engine():
    # In-memory SQLite. StaticPool keeps every session on the same connection,
    # otherwise each one would get its own empty database.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    engine.dispose()


@pytest.fixture
def anon_client(db_engine):
    """A client carrying no token."""
    TestingSession = sessionmaker(bind=db_engine, autocommit=False, autoflush=False)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def token(anon_client):
    """Register a user and log in, returning a usable access token."""
    anon_client.post(
        "/auth/register",
        json={"email": USER_EMAIL, "password": USER_PASSWORD},
    )
    r = anon_client.post(
        "/auth/login",
        data={"username": USER_EMAIL, "password": USER_PASSWORD},
    )
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


@pytest.fixture
def client(anon_client, token):
    """A logged-in client, against the same database as anon_client."""
    anon_client.headers.update({"Authorization": f"Bearer {token}"})
    return anon_client
