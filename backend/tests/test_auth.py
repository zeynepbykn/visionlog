"""Gerçek veritabanıyla kullanıcı girişi ve yetki denetimi."""

import uuid

from fastapi.testclient import TestClient
import pytest

from app.auth import hash_password, require_user
from app.db.database import get_connection
from app.main import app


@pytest.mark.parametrize("role", ["platform_admin", "business_admin", "viewer"])
def test_only_event_reviewer_can_review(role):
    app.dependency_overrides[require_user] = lambda: {"id": 1, "role": role, "organization_id": 1 if role != "platform_admin" else None}
    try:
        with TestClient(app) as client:
            result = client.put('/api/events/1/review', json={"decision": "confirmed", "note": ""})
            assert result.status_code == 403
    finally:
        app.dependency_overrides.pop(require_user, None)


def test_login_session_roles_and_logout():
    email = f"login-test-{uuid.uuid4().hex}@example.invalid"
    password = "yerel-test-parolasi-uzun"
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (email, name, role, password_hash, organization_id) VALUES (%s, %s, 'viewer', %s, 1) RETURNING id",
                (email, "Test İzleyici", hash_password(password)),
            )
            user_id = cur.fetchone()[0]
        conn.commit()
    try:
        with TestClient(app) as client:
            assert client.get('/api/auth/me').status_code == 401
            assert client.get('/api/videos').status_code == 401
            assert client.post('/api/auth/login', json={"email": email, "password": "yanlis"}).status_code == 401
            result = client.post('/api/auth/login', json={"email": email, "password": password})
            assert result.status_code == 200
            assert result.json()["role"] == "viewer"
            assert client.get('/api/auth/me').json()["email"] == email
            assert client.get('/api/videos').status_code == 200
            assert client.post('/api/analyses', json={"video_id": 1, "zone_id": 7}).status_code == 403
            assert client.put('/api/events/1/review', json={"decision": "confirmed", "note": ""}).status_code == 403
            assert client.post('/api/auth/logout').status_code == 204
            assert client.get('/api/auth/me').status_code == 401
    finally:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM users WHERE id = %s", (user_id,))
            conn.commit()
