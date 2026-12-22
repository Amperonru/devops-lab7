"""Additional tests included in Full tests after a push to main."""

import pytest


def test_list_users(client, user):
    response = client.get("/api/v1/users/")
    assert response.status_code == 200
    assert response.json() == [user]


def test_list_empty_database(client):
    response = client.get("/api/v1/users/")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize("data", [
    {},
    {"name": "No age"},
    {"age": 20},
    {"name": "Wrong age", "age": "invalid"},
])
def test_reject_invalid_user(client, data):
    response = client.post("/api/v1/users/", json=data)
    assert response.status_code == 422
    assert client.get("/api/v1/users/").json() == []


def test_default_male(client):
    response = client.post("/api/v1/users/", json={"name": "Default", "age": 20})
    assert response.status_code == 201
    assert client.get(f"/api/v1/users/{response.json()}").json()["male"] is True


def test_partial_update_preserves_other_fields(client, user):
    response = client.put(f"/api/v1/users/{user['id']}", json={"name": "Updated"})
    assert response.status_code == 204
    assert client.get(f"/api/v1/users/{user['id']}").json() == {**user, "name": "Updated"}


def test_update_missing_user(client):
    response = client.put("/api/v1/users/999999", json={"name": "Missing"})
    assert response.status_code == 404


def test_delete_missing_user(client):
    response = client.delete("/api/v1/users", params={"user_id": 999999})
    assert response.status_code == 404
