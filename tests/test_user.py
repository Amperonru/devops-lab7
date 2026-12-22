"""CRUD regression tests adapted from Lab4 to the Lab6 backend API."""


def test_get_existing_user(client, user):
    response = client.get(f"/api/v1/users/{user['id']}")
    assert response.status_code == 200
    assert response.json() == user


def test_get_missing_user(client):
    response = client.get("/api/v1/users/999999")
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_create_user(client):
    data = {"name": "Petr Petrov", "age": 30, "male": False}
    response = client.post("/api/v1/users/", json=data)
    assert response.status_code == 201
    user_id = response.json()
    assert type(user_id) is int
    response = client.get(f"/api/v1/users/{user_id}")
    assert response.status_code == 200
    assert response.json() == {"id": user_id, **data}


def test_update_user(client, user):
    response = client.put(
        f"/api/v1/users/{user['id']}",
        json={"name": "New Name", "age": 0, "male": False},
    )
    assert response.status_code == 204
    assert response.content == b""
    response = client.get(f"/api/v1/users/{user['id']}")
    assert response.status_code == 200
    assert response.json() == {
        "id": user["id"], "name": "New Name", "age": 0, "male": False,
    }


def test_delete_user(client, user):
    response = client.delete("/api/v1/users", params={"user_id": user["id"]})
    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/api/v1/users/{user['id']}").status_code == 404
