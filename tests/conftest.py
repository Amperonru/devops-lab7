"""Integration tests use a separate, disposable PostgreSQL database."""

import os

import pytest
from fastapi.testclient import TestClient

# Set these before importing the application: Settings is created at import time.
for key, default in {
    "DB_ADDR": "127.0.0.1",
    "DB_PORT": "5547",
    "DB_USER": "postgres",
    "DB_PASSWORD": "postgres",
    "DB_NAME": "devopslab7_test",
}.items():
    os.environ[key] = os.environ.get(f"TEST_{key}", default)

if not os.environ["DB_NAME"].endswith("_test"):
    raise pytest.UsageError("TEST_DB_NAME must end with _test: tests reset its tables")

from user_backend.__main__ import app  # noqa: E402
from user_backend.db.session import engine  # noqa: E402
from user_backend.models.base import Base  # noqa: E402
from user_backend.models.user import User  # noqa: E402, F401


@pytest.fixture(autouse=True)
def database():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


@pytest.fixture
def client(database):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def user(client):
    data = {"name": "Ivan Ivanov", "age": 25, "male": True}
    response = client.post("/api/v1/users/", json=data)
    assert response.status_code == 201
    return {"id": response.json(), **data}
