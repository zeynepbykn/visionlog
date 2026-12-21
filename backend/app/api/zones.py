"""Bölge (Zone) ekleme ve listeleme endpoint'leri (/api/videos/{video_id}/zones)."""

from fastapi import APIRouter, Depends, HTTPException
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from app.db.database import get_connection
from app.auth import require_editor, require_organization
from app.schemas.rule import CapacitySettings, RestrictedEntrySettings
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

            capacity = (
                Jsonb(CapacitySettings(max_people=payload.max_people, min_consecutive_frames=3).model_dump())
                if payload.max_people is not None else None
            )
            # Jsonb(...): Python listesini PostgreSQL'in JSONB sütununa uygun formata çevirir
            cur.execute(
                """
                INSERT INTO zones (video_id, name, points, restricted_entry_enabled, capacity_settings)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, video_id, name, points, restricted_entry_enabled, created_at,
                          capacity_settings->'max_people' AS max_people
                """,
                (video_id, payload.name, Jsonb(payload.points), payload.restricted_entry_enabled, capacity),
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
                SELECT id, video_id, name, points, restricted_entry_enabled, created_at,
                       (capacity_settings->>'max_people')::integer AS max_people
                FROM zones
                WHERE video_id = %s
                ORDER BY id ASC
                """,
                (video_id,),
            )
            return cur.fetchall()


@router.get("/{zone_id}/restricted-entry", response_model=RestrictedEntrySettings)
def get_restricted_entry_settings(
    video_id: int, zone_id: int, user: dict = Depends(require_editor),
):
    with get_connection() as conn:
        row = conn.execute(
            """SELECT z.rule_settings FROM zones z JOIN videos v ON v.id = z.video_id
               WHERE z.id = %s AND v.id = %s AND v.organization_id = %s""",
            (zone_id, video_id, user["organization_id"]),
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Bölge bulunamadı.")
        return row[0]


@router.put("/{zone_id}/restricted-entry", response_model=RestrictedEntrySettings)
def update_restricted_entry_settings(
    video_id: int, zone_id: int, payload: RestrictedEntrySettings, user: dict = Depends(require_editor),
):
    with get_connection() as conn:
        row = conn.execute(
            """UPDATE zones z SET rule_settings = %s
               FROM videos v
               WHERE z.video_id = v.id AND z.id = %s AND v.id = %s AND v.organization_id = %s
               RETURNING z.rule_settings""",
            (Jsonb(payload.model_dump()), zone_id, video_id, user["organization_id"]),
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Bölge bulunamadı.")
        return row[0]


@router.get("/{zone_id}/capacity", response_model=CapacitySettings | None)
def get_capacity_settings(video_id: int, zone_id: int, user: dict = Depends(require_editor)):
    with get_connection() as conn:
        row = conn.execute(
            """SELECT z.capacity_settings FROM zones z JOIN videos v ON v.id = z.video_id
               WHERE z.id = %s AND v.id = %s AND v.organization_id = %s""",
            (zone_id, video_id, user["organization_id"]),
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Bölge bulunamadı.")
        return row[0]


@router.put("/{zone_id}/capacity", response_model=CapacitySettings)
def update_capacity_settings(
    video_id: int, zone_id: int, payload: CapacitySettings, user: dict = Depends(require_editor),
):
    with get_connection() as conn:
        row = conn.execute(
            """UPDATE zones z SET capacity_settings = %s
               FROM videos v
               WHERE z.video_id = v.id AND z.id = %s AND v.id = %s AND v.organization_id = %s
               RETURNING z.capacity_settings""",
            (Jsonb(payload.model_dump()), zone_id, video_id, user["organization_id"]),
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Bölge bulunamadı.")
        return row[0]
