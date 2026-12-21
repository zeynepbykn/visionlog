from fastapi.testclient import TestClient

from app.auth import hash_password
from app.db.database import get_connection
from app.main import app


def test_team_admin_can_add_change_role_and_revoke_access():
    password = "local-test-password!"
    with get_connection() as conn:
        other_org = conn.execute(
            "INSERT INTO organizations (name) VALUES ('Other team') RETURNING id"
        ).fetchone()[0]
        users = [
            ("owner@example.test", "Owner", "business_admin", 1),
            ("foreign@example.test", "Other user", "viewer", other_org),
            ("platform@example.test", "Platform", "platform_admin", None),
        ]
        ids = [
            conn.execute(
                """INSERT INTO users (email, name, role, organization_id, password_hash)
                   VALUES (%s, %s, %s, %s, %s) RETURNING id""",
                (*row, hash_password(password)),
            ).fetchone()[0]
            for row in users
        ]

    employee_email = "worker@example.test"
    try:
        with (
            TestClient(app) as owner,
            TestClient(app) as employee,
            TestClient(app) as platform,
        ):
            assert owner.get("/api/team").status_code == 401
            assert owner.post("/api/auth/login", json={"email": users[0][0], "password": password}).status_code == 200
            assert platform.post("/api/auth/login", json={"email": users[2][0], "password": password}).status_code == 200
            assert platform.get("/api/team").status_code == 403

            payload = {"name": "Example Employee", "email": employee_email.upper(), "password": password, "role": "viewer"}
            assert owner.post("/api/team", json={**payload, "role": "business_admin"}).status_code == 422
            assert owner.post("/api/team", json={**payload, "organization_id": other_org}).status_code == 422
            assert owner.post("/api/team", json={**payload, "password": "short"}).status_code == 422
            assert owner.post("/api/team", json={**payload, "email": "bad@"}).status_code == 422
            response = owner.post("/api/team", json=payload)
            assert response.status_code == 201
            created = response.json()
            assert created["email"] == employee_email
            assert set(created) == {"id", "name", "email", "role", "is_active"}
            employee_id = created["id"]
            assert owner.post("/api/team", json=payload).status_code == 409
            assert owner.get("/api/team").json() == [created]

            for forbidden in ids:
                assert owner.put(f"/api/team/{forbidden}/role", json={"role": "viewer"}).status_code == 404
                assert owner.put(f"/api/team/{forbidden}/deactivate").status_code == 404

            login = {"email": employee_email, "password": password}
            assert employee.post("/api/auth/login", json=login).status_code == 200
            assert employee.get("/api/team").status_code == 403
            assert employee.post("/api/team", json=payload).status_code == 403
            assert employee.put(f"/api/team/{employee_id}/role", json={"role": "event_reviewer"}).status_code == 403
            assert employee.put(f"/api/team/{employee_id}/deactivate").status_code == 403

            response = owner.put(f"/api/team/{employee_id}/role", json={"role": "event_reviewer"})
            assert response.status_code == 200
            assert employee.get("/api/auth/me").json()["role"] == "event_reviewer"
            response = owner.put(f"/api/team/{employee_id}/deactivate")
            assert response.status_code == 200
            assert response.json()["is_active"] is False
            assert employee.get("/api/auth/me").status_code == 401
            assert employee.post("/api/auth/login", json=login).status_code == 401
            with get_connection() as conn:
                assert conn.execute("SELECT count(*) FROM user_sessions WHERE user_id = %s", (employee_id,)).fetchone() == (0,)
    finally:
        with get_connection() as conn:
            conn.execute("DELETE FROM users WHERE email = ANY(%s)", ([row[0] for row in users] + [employee_email],))
            conn.execute("DELETE FROM organizations WHERE id = %s", (other_org,))

