"""Gerçek veritabanıyla kullanıcı girişi ve yetki denetimi."""

import uuid

from fastapi.testclient import TestClient

from app.auth import hash_password
from app.db.database import get_connection
from app.main import app


def test_login_session_roles_and_logout():
    email = f"login-test-{uuid.uuid4().hex}@example.invalid"
    password = "yerel-test-parolasi-uzun"
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (email, name, role, password_hash) VALUES (%s, %s, 'viewer', %s) RETURNING id",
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
            assert client.post('/api/analyses', json={"video_id": 1}).status_code == 403
            assert client.put('/api/events/1/review', json={"decision": "confirmed", "note": ""}).status_code == 403
            assert client.post('/api/auth/logout').status_code == 204
            assert client.get('/api/auth/me').status_code == 401
    finally:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM users WHERE id = %s", (user_id,))
            conn.commit()
