"""Yerel prototip için parola ve sunucu tarafı oturum doğrulaması."""

import hashlib
import hmac
import os
import secrets

from fastapi import Cookie, Depends, HTTPException
from psycopg.rows import dict_row

from app.db.database import get_connection

COOKIE_NAME = "visionlog_session"
PASSWORD_ITERATIONS = 600_000


def hash_password(password: str) -> str:
    """Parolayı rastgele tuzla PBKDF2 biçiminde saklar."""
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS)
    return f"pbkdf2_sha256${PASSWORD_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algorithm, iterations, salt, expected = stored.split("$")
        if algorithm != "pbkdf2_sha256" or not 1 <= int(iterations) <= 1_000_000:
            return False
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), int(iterations))
        return hmac.compare_digest(digest, bytes.fromhex(expected))
    except (ValueError, TypeError):
        return False


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def require_user(visionlog_session: str | None = Cookie(default=None)) -> dict:
    if not visionlog_session:
        raise HTTPException(status_code=401, detail="Giriş yapmanız gerekiyor.")
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """SELECT u.id, u.email, u.name, u.role, u.organization_id
                   FROM user_sessions s JOIN users u ON u.id = s.user_id
                   WHERE s.token_hash = %s AND s.expires_at > NOW() AND u.is_active""",
                (token_hash(visionlog_session),),
            )
            user = cur.fetchone()
    if user is None:
        raise HTTPException(status_code=401, detail="Oturum geçersiz veya süresi dolmuş.")
    return user


def require_organization(user: dict = Depends(require_user)) -> dict:
    if user["role"] == "platform_admin" or user.get("organization_id") is None:
        raise HTTPException(status_code=403, detail="Bu işlem için bir işletme hesabı gerekiyor.")
    return user


def require_reviewer(user: dict = Depends(require_organization)) -> dict:
    if user["role"] != "event_reviewer":
        raise HTTPException(status_code=403, detail="Olay değerlendirme yetkiniz yok.")
    return user


def require_editor(user: dict = Depends(require_organization)) -> dict:
    if user["role"] != "business_admin":
        raise HTTPException(status_code=403, detail="Video, bölge veya analiz oluşturma yetkiniz yok.")
    return user


def cookie_secure() -> bool:
    return os.getenv("COOKIE_SECURE", "false").lower() == "true"
