from __future__ import annotations


def test_register_user(client):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Employee One",
            "email": "employee1@example.com",
            "password": "Password@123",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["access_token"]
    assert body["user"]["role"] == "EMPLOYEE"
    assert body["user"]["email"] == "employee1@example.com"


def test_login_user(client):
    client.post(
        "/api/auth/register",
        json={
            "name": "Employee Two",
            "email": "employee2@example.com",
            "password": "Password@123",
        },
    )

    response = client.post(
        "/api/auth/login",
        json={
            "email": "employee2@example.com",
            "password": "Password@123",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["access_token"]
    assert body["token_type"] == "bearer"
    assert body["user"]["email"] == "employee2@example.com"


def test_invalid_login(client):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "missing@example.com",
            "password": "WrongPassword@123",
        },
    )

    assert response.status_code == 401
    assert response.json()["message"] == "Invalid email or password."
