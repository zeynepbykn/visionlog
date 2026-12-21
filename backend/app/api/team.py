"""İşletme yöneticisinin kendi çalışan hesaplarını yönetmesine izin verir."""

import re
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from psycopg.rows import dict_row
from pydantic import BaseModel, ConfigDict, Field, SecretStr

from app.auth import hash_password, require_organization
from app.db.database import get_connection

router = APIRouter(prefix="/api/team", tags=["team"])
EmployeeRole = Literal["event_reviewer", "viewer"]
EMPLOYEE_ROLES = ["event_reviewer", "viewer"]


def require_team_admin(user: dict = Depends(require_organization)) -> dict:
    if user["role"] != "business_admin":
        raise HTTPException(403, "Ekip yönetimi için işletme yöneticisi olmalısınız.")
    return user


class EmployeeRoleChange(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: EmployeeRole


class EmployeeCreate(EmployeeRoleChange):
    name: str = Field(min_length=1, max_length=120)
    email: str = Field(min_length=3, max_length=254)
    password: SecretStr


class EmployeeResponse(BaseModel):
    id: int
    name: str
    email: str
    role: EmployeeRole
    is_active: bool


@router.get("", response_model=list[EmployeeResponse])
def list_employees(user: dict = Depends(require_team_admin)):
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """SELECT id, name, email, role, is_active FROM users
                   WHERE organization_id = %s AND role = ANY(%s)
                   ORDER BY is_active DESC, lower(name), id""",
                (user["organization_id"], EMPLOYEE_ROLES),
            )
            return cur.fetchall()


@router.post("", response_model=EmployeeResponse, status_code=201)
def create_employee(payload: EmployeeCreate, user: dict = Depends(require_team_admin)):
    name = payload.name.strip()
    email = payload.email.strip().lower()
    password = payload.password.get_secret_value()
    if not name:
        raise HTTPException(422, "Çalışanın adını girin.")
    if not re.fullmatch(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+", email):
        raise HTTPException(422, "Geçerli bir e-posta adresi girin.")
    if not 12 <= len(password) <= 128:
        raise HTTPException(422, "Parola 12 ile 128 karakter arasında olmalıdır.")

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """INSERT INTO users (name, email, password_hash, role, organization_id)
                   VALUES (%s, %s, %s, %s, %s)
                   ON CONFLICT (email) DO NOTHING
                   RETURNING id, name, email, role, is_active""",
                (name, email, hash_password(password), payload.role, user["organization_id"]),
            )
            employee = cur.fetchone()
            if employee is None:
                raise HTTPException(409, "Bu e-posta adresiyle hesap oluşturulamadı.")
            return employee


@router.put("/{employee_id}/role", response_model=EmployeeResponse)
def change_employee_role(
    employee_id: int, payload: EmployeeRoleChange, user: dict = Depends(require_team_admin),
):
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """UPDATE users SET role = %s
                   WHERE id = %s AND organization_id = %s AND role = ANY(%s) AND is_active
                   RETURNING id, name, email, role, is_active""",
                (payload.role, employee_id, user["organization_id"], EMPLOYEE_ROLES),
            )
            employee = cur.fetchone()
            if employee is None:
                raise HTTPException(404, "Etkin çalışan hesabı bulunamadı.")
            return employee


@router.put("/{employee_id}/deactivate", response_model=EmployeeResponse)
def deactivate_employee(employee_id: int, user: dict = Depends(require_team_admin)):
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """UPDATE users SET is_active = FALSE
                   WHERE id = %s AND organization_id = %s AND role = ANY(%s)
                   RETURNING id, name, email, role, is_active""",
                (employee_id, user["organization_id"], EMPLOYEE_ROLES),
            )
            employee = cur.fetchone()
            if employee is None:
                raise HTTPException(404, "Çalışan hesabı bulunamadı.")
            cur.execute("DELETE FROM user_sessions WHERE user_id = %s", (employee_id,))
            return employee
