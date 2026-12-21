"""Bölge (Zone) ekleme ve listeleme endpoint'leri (/api/videos/{video_id}/zones)."""

from fastapi import APIRouter, Depends, HTTPException
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from app.db.database import get_connection
from app.auth import require_editor, require_organization
from app.schemas.zone import ZoneCreate, ZoneResponse

# Bölgeler her zaman belirli bir videoya bağlı olduğu için prefix bu şekilde tanımlanır
router = APIRouter(prefix="/api/videos/{video_id}/zones", tags=["zones"])


@router.post("", response_model=ZoneResponse, status_code=201)
def create_zone(video_id: int, payload: ZoneCreate, user: dict = Depends(require_editor)):
    """Belirtilen videoya yeni bir izleme/yasaklı bölge ekler."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            # Önce bu id'ye sahip bir video gerçekten var mı kontrol ediyoruz
            cur.execute(
                "SELECT id FROM videos WHERE id = %s AND organization_id = %s",
                (video_id, user["organization_id"]),
            )
            if cur.fetchone() is None:
                raise HTTPException(status_code=404, detail="Video bulunamadı.")

            # Jsonb(...): Python listesini PostgreSQL'in JSONB sütununa uygun formata çevirir
            cur.execute(
                """
                INSERT INTO zones (video_id, name, points)
                VALUES (%s, %s, %s)
                RETURNING id, video_id, name, points, created_at
                """,
                (video_id, payload.name, Jsonb(payload.points)),
            )
            zone = cur.fetchone()
        conn.commit()

    return zone


@router.get("", response_model=list[ZoneResponse])
def list_zones(video_id: int, user: dict = Depends(require_organization)):
    """Belirtilen videoya ait tüm bölgeleri listeler."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                "SELECT id FROM videos WHERE id = %s AND organization_id = %s",
                (video_id, user["organization_id"]),
            )
            if cur.fetchone() is None:
                raise HTTPException(status_code=404, detail="Video bulunamadı.")

            cur.execute(
                """
                SELECT id, video_id, name, points, created_at
                FROM zones
                WHERE video_id = %s
                ORDER BY id ASC
                """,
                (video_id,),
            )
            return cur.fetchall()
