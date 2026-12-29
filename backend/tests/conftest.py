import os
import sys
import tempfile
from pathlib import Path

import pytest

# CI points this at PostgreSQL. Locally the tests use a throwaway SQLite file.
os.environ.setdefault("DATABASE_URL", f"sqlite:///{Path(tempfile.mkdtemp()) / 'test.db'}")
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi.testclient import TestClient  # noqa: E402

from app.auth.throttle import login_throttle  # noqa: E402
from app.core.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402
from seed import seed  # noqa: E402

PASSWORD = "test-password"


class Api:
    """Calls the API as one user."""

    def __init__(self, client, username):
        self.client = client
        reply = client.post("/auth/login", data={"username": username, "password": PASSWORD})
        assert reply.status_code == 200, reply.text
        self.headers = {"Authorization": f"Bearer {reply.json()['access_token']}"}

    def __call__(self, method, path, expect=200, **options):
        reply = self.client.request(method, path, headers=self.headers, **options)
        assert reply.status_code == expect, f"{method} {path}: {reply.status_code} {reply.text[:300]}"
        return reply.json() if "json" in reply.headers.get("content-type", "") else reply


@pytest.fixture(scope="session")
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def fresh_database():
    login_throttle._failures.clear()
    Base.metadata.drop_all(engine)
    seed(PASSWORD)


@pytest.fixture
def unit(client):
    return Api(client, "unit")


@pytest.fixture
def officer(client):
    return Api(client, "control_officer")


@pytest.fixture
def keeper(client):
    return Api(client, "store_keeper")


@pytest.fixture
def operations(client):
    return Api(client, "operations")
