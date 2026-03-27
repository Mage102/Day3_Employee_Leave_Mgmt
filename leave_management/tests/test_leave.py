from __future__ import annotations

from datetime import date, timedelta


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _login(client, email: str, password: str) -> str:
    response = client.post(
        "/api/auth/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def test_employee_apply_leave(client):
    admin_token = _login(client, "admin@elms.local", "Admin@123")

    department_response = client.post(
        "/api/admin/departments",
        json={"name": "Engineering"},
        headers=_auth_headers(admin_token),
    )
    department_id = department_response.json()["id"]

    client.post(
        "/api/admin/users",
        json={
            "name": "Employee User",
            "email": "employee@example.com",
            "password": "Password@123",
            "role": "EMPLOYEE",
            "department_id": department_id,
        },
        headers=_auth_headers(admin_token),
    )

    employee_token = _login(client, "employee@example.com", "Password@123")

    response = client.post(
        "/api/employee/leaves",
        json={
            "start_date": str(date.today() + timedelta(days=2)),
            "end_date": str(date.today() + timedelta(days=4)),
            "reason": "Family function",
        },
        headers=_auth_headers(employee_token),
    )

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "PENDING"
    assert body["reason"] == "Family function"


def test_manager_approve_leave(client):
    admin_token = _login(client, "admin@elms.local", "Admin@123")

    department_response = client.post(
        "/api/admin/departments",
        json={"name": "Support"},
        headers=_auth_headers(admin_token),
    )
    department_id = department_response.json()["id"]

    manager_response = client.post(
        "/api/admin/users",
        json={
            "name": "Manager User",
            "email": "manager@example.com",
            "password": "Password@123",
            "role": "MANAGER",
            "department_id": department_id,
        },
        headers=_auth_headers(admin_token),
    )
    manager_id = manager_response.json()["id"]

    client.put(
        f"/api/admin/departments/{department_id}/manager",
        json={"manager_id": manager_id},
        headers=_auth_headers(admin_token),
    )

    client.post(
        "/api/admin/users",
        json={
            "name": "Employee User",
            "email": "staff@example.com",
            "password": "Password@123",
            "role": "EMPLOYEE",
            "department_id": department_id,
        },
        headers=_auth_headers(admin_token),
    )

    employee_token = _login(client, "staff@example.com", "Password@123")
    leave_response = client.post(
        "/api/employee/leaves",
        json={
            "start_date": str(date.today() + timedelta(days=3)),
            "end_date": str(date.today() + timedelta(days=5)),
            "reason": "Medical leave",
        },
        headers=_auth_headers(employee_token),
    )
    leave_id = leave_response.json()["id"]

    manager_token = _login(client, "manager@example.com", "Password@123")
    response = client.patch(
        f"/api/manager/leaves/{leave_id}/status",
        json={"status": "APPROVED"},
        headers=_auth_headers(manager_token),
    )

    assert response.status_code == 200
    assert response.json()["status"] == "APPROVED"


def test_unauthorized_access(client):
    client.post(
        "/api/auth/register",
        json={
            "name": "Unauthorized Employee",
            "email": "unauth@example.com",
            "password": "Password@123",
        },
    )
    employee_token = _login(client, "unauth@example.com", "Password@123")

    response = client.get(
        "/api/admin/leaves",
        headers=_auth_headers(employee_token),
    )

    assert response.status_code == 403
    assert response.json()["message"] == "You do not have permission to access this resource."
