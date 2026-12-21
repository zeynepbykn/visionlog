"""Kullanıcı girişi, oturum bilgisi ve çıkış uçları."""

import secrets

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from pydantic import BaseModel, Field
from psycopg.rows import dict_row

from app.auth import COOKIE_NAME, cookie_secure, require_user, token_hash, verify_password
from app.db.database import get_connection

router = APIRouter(prefix="/api/auth", tags=["auth"])


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1)


class UserResponse(BaseModel):
    id: int
    email: str
    name: str
    role: str
    organization_id: int | None = None


@router.post("/login", response_model=UserResponse)
def login(payload: LoginRequest, response: Response):
    email = payload.email.strip().lower()
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                "SELECT id, email, name, role, organization_id, password_hash FROM users WHERE email = %s AND is_active FOR SHARE",
                (email,),
            )
            user = cur.fetchone()
            if user is None or not verify_password(payload.password, user["password_hash"]):
                raise HTTPException(status_code=401, detail="E-posta veya parola hatalı.")
            token = secrets.token_urlsafe(32)
            cur.execute(
                """INSERT INTO user_sessions (token_hash, user_id, expires_at)
                   VALUES (%s, %s, NOW() + INTERVAL '8 hours')""",
                (token_hash(token), user["id"]),
            )
        conn.commit()
    response.set_cookie(
        COOKIE_NAME, token, max_age=8 * 60 * 60,
        httponly=True, samesite="lax", secure=cookie_secure(), path="/api",
    )
    return {key: user[key] for key in ("id", "email", "name", "role", "organization_id")}


@router.get("/me", response_model=UserResponse)
def me(user: dict = Depends(require_user)):
    return user


@router.post("/logout", status_code=204)
def logout(response: Response, user: dict = Depends(require_user), visionlog_session: str | None = Cookie(default=None)):
    # Yalnızca bu tarayıcıdaki oturumu kapat.
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM user_sessions WHERE token_hash = %s AND user_id = %s", (token_hash(visionlog_session), user["id"]))
        conn.commit()
    response.delete_cookie(COOKIE_NAME, path="/api")
