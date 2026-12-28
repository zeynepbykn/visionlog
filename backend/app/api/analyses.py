"""Analiz başlatma, durum sorgulama, olay listeleme ve kanıt sunumu endpoint'leri."""

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from app.db.analysis_lock import recover_interrupted
from app.db.database import get_connection
from app.auth import require_editor, require_organization, require_reviewer
from app.schemas.analysis import (
    ActiveAnalysisResponse, AnalysisCreate, AnalysisDetailResponse, AnalysisHistoryPage,
    AnalysisResponse, EventResponse, EventReview, ReviewQueuePage, ReviewQueueStatus,
)
from app.schemas.improvement import EventImprovementResponse, EventImprovementUpsert

router = APIRouter(prefix="/api", tags=["analyses"])


@router.get("/analyses", response_model=AnalysisHistoryPage)
def list_analysis_history(
    before_id: int | None = Query(default=None, gt=0),
    limit: int = Query(default=20, ge=1, le=50),
    user: dict = Depends(require_organization),
):
    """İşletmenin sona ermiş analizlerini en yeni işten başlayarak sayfalar."""
    query = """
        SELECT a.id, a.video_id, v.filename AS video_name, z.name AS zone_name, a.rule_type, a.status, a.created_at,
               a.passage_result - 'passages' AS passage_summary
        FROM analyses a
        JOIN videos v ON v.id = a.video_id
        LEFT JOIN zones z ON z.id = a.zone_id AND z.video_id = v.id
        WHERE v.organization_id = %s AND a.status IN ('completed', 'failed', 'cancelled')
    """
    params = [user["organization_id"]]
    if before_id is not None:
        query += " AND a.id < %s"
        params.append(before_id)
    query += " ORDER BY a.id DESC LIMIT %s"
    params.append(limit + 1)

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(query, params)
            rows = cur.fetchall()
    return {
        "items": rows[:limit],
        "next_before_id": rows[limit - 1]["id"] if len(rows) > limit else None,
    }


@router.post("/analyses", response_model=AnalysisResponse, status_code=201)
def create_analysis(payload: AnalysisCreate, user: dict = Depends(require_editor)):
    """Belirtilen video için 'queued' durumunda yeni analiz işi açar."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            # 1. Video veritabanında gerçekten var mı kontrol et
            cur.execute(
                "SELECT id FROM videos WHERE id = %s AND organization_id = %s",
                (payload.video_id, user["organization_id"]),
            )
            if cur.fetchone() is None:
                raise HTTPException(status_code=404, detail="Video bulunamadı.")

            cur.execute(
                """SELECT rule_settings, restricted_entry_enabled, capacity_settings
                   FROM zones WHERE id = %s AND video_id = %s""",
                (payload.zone_id, payload.video_id),
            )
            zone = cur.fetchone()
            if zone is None:
                raise HTTPException(status_code=422, detail="Seçilen bölge bu videoya ait değil.")

            enabled_rules = {}
            if zone["restricted_entry_enabled"]:
                enabled_rules["restricted_entry"] = zone["rule_settings"]
            if zone["capacity_settings"] is not None:
                enabled_rules["capacity_exceeded"] = zone["capacity_settings"]

            rule_type = payload.rule_type
            if rule_type is None:
                rule_type = "combined" if len(enabled_rules) == 2 else next(iter(enabled_rules), None)
            settings = enabled_rules if rule_type == "combined" and len(enabled_rules) == 2 else enabled_rules.get(rule_type)
            if settings is None:
                raise HTTPException(status_code=422, detail="Seçilen kural bu bölgede etkin değil.")

            recover_interrupted(conn)
            # 2. Tek aktif analiz kuralı: Sırada veya çalışan başka analiz varsa 409 dön
            cur.execute(
                """
                SELECT id FROM analyses
                WHERE status IN ('queued', 'running')
                LIMIT 1
                """
            )
            if cur.fetchone() is not None:
                raise HTTPException(
                    status_code=409,
                    detail="Şu an aktif (queued/running) bir analiz zaten mevcut.",
                )

            # 3. Yeni analiz kaydını 'queued' durumuyla oluştur
            cur.execute(
                """
                INSERT INTO analyses (video_id, zone_id, rule_type, rule_settings, passage_config, status)
                VALUES (%s, %s, %s, %s, %s, 'queued')
                RETURNING id, video_id, zone_id, rule_type, status, error_message, started_at, finished_at, created_at, passage_config, passage_result
                """,
                (payload.video_id, payload.zone_id, rule_type, Jsonb(settings),
                 Jsonb(payload.passage_config.model_dump()) if payload.passage_config else None),
            )
            analysis = cur.fetchone()
        conn.commit()

    return analysis


def require_owned_analysis(conn, analysis_id: int, organization_id: int) -> None:
    row = conn.execute(
        """SELECT a.id FROM analyses a JOIN videos v ON v.id = a.video_id
           WHERE a.id = %s AND v.organization_id = %s""",
        (analysis_id, organization_id),
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Analiz bulunamadı.")


@router.get("/analyses/active", response_model=ActiveAnalysisResponse | None)
def get_active_analysis(user: dict = Depends(require_editor)):
    """Seçili videodan bağımsız olarak işletmenin etkin işini döndürür."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """SELECT a.*, v.filename AS video_name
                   FROM analyses a JOIN videos v ON v.id = a.video_id
                   WHERE v.organization_id = %s AND a.status IN ('queued', 'running')
                   ORDER BY a.id DESC LIMIT 1""",
                (user["organization_id"],),
            )
            analysis = cur.fetchone()
            if analysis is None or analysis["status"] == "queued":
                return analysis

            recover_interrupted(conn, analysis["id"])
            cur.execute(
                """SELECT a.*, v.filename AS video_name
                   FROM analyses a JOIN videos v ON v.id = a.video_id
                   WHERE a.id = %s AND v.organization_id = %s AND a.status IN ('queued', 'running')""",
                (analysis["id"], user["organization_id"]),
            )
            return cur.fetchone()


@router.post("/analyses/{analysis_id}/cancel", response_model=AnalysisResponse)
def cancel_analysis(analysis_id: int, user: dict = Depends(require_editor)):
    """Kuyruktaki işi sonlandırır, çalışan işe durdurma isteği bırakır."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """SELECT a.* FROM analyses a JOIN videos v ON v.id = a.video_id
                   WHERE a.id = %s AND v.organization_id = %s FOR UPDATE OF a""",
                (analysis_id, user["organization_id"]),
            )
            analysis = cur.fetchone()
            if analysis is None:
                raise HTTPException(status_code=404, detail="Analiz bulunamadı.")
            if analysis["status"] not in {"queued", "running"} or analysis["cancel_requested_at"] is not None:
                return analysis
            cur.execute(
                """UPDATE analyses
                   SET cancel_requested_at = NOW(),
                       status = CASE WHEN status = 'queued' THEN 'cancelled' ELSE status END,
                       finished_at = CASE WHEN status = 'queued' THEN NOW() ELSE finished_at END
                   WHERE id = %s RETURNING *""",
                (analysis_id,),
            )
            return cur.fetchone()


@router.get("/analyses/{analysis_id}", response_model=AnalysisDetailResponse)
def get_analysis(analysis_id: int, user: dict = Depends(require_organization)):
    """Tek bir analiz işinin güncel durumunu döndürür."""
    with get_connection() as conn:
        require_owned_analysis(conn, analysis_id, user["organization_id"])
        recover_interrupted(conn, analysis_id)
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT a.*, v.filename AS video_name, z.name AS zone_name
                FROM analyses a JOIN videos v ON v.id = a.video_id
                LEFT JOIN zones z ON z.id = a.zone_id AND z.video_id = v.id
                WHERE a.id = %s AND v.organization_id = %s
                """,
                (analysis_id, user["organization_id"]),
            )
            analysis = cur.fetchone()

    if analysis is None:
        raise HTTPException(status_code=404, detail="Analiz bulunamadı.")

    return analysis


@router.get("/analyses/{analysis_id}/events", response_model=list[EventResponse])
def list_analysis_events(analysis_id: int, user: dict = Depends(require_organization)):
    """Belirtilen analize ait tüm olayları video zamanına göre sıralı döndürür."""
    with get_connection() as conn:
        require_owned_analysis(conn, analysis_id, user["organization_id"])
        with conn.cursor(row_factory=dict_row) as cur:

            cur.execute(
                """
                SELECT id, organization_id, analysis_id, video_id, zone_id, track_id,
                       event_type, started_at_s, ended_at_s, evidence_timestamp_s,
                       confidence, metadata, review_status, review_note, reviewed_at, created_at
                FROM events
                WHERE analysis_id = %s AND organization_id = %s
                ORDER BY started_at_s ASC, id ASC
                """,
                (analysis_id, user["organization_id"]),
            )
            return cur.fetchall()


@router.get("/analyses/{analysis_id}/frames")
def list_analysis_frames(
    analysis_id: int,
    after_frame_index: int | None = Query(default=None, ge=-1),
    user: dict = Depends(require_organization),
):
    """Analiz sürerken veya bitince kaydedilmiş yeni kare kutularını döndürür."""
    with get_connection() as conn:
        require_owned_analysis(conn, analysis_id, user["organization_id"])
        with conn.cursor(row_factory=dict_row) as cur:
            if after_frame_index is None:
                cur.execute(
                    """SELECT frame_index, timestamp_s, detections FROM analysis_frames
                       WHERE analysis_id = %s ORDER BY frame_index""",
                    (analysis_id,),
                )
            else:
                cur.execute(
                    """SELECT frame_index, timestamp_s, detections FROM analysis_frames
                       WHERE analysis_id = %s AND frame_index > %s ORDER BY frame_index""",
                    (analysis_id, after_frame_index),
                )
            return cur.fetchall()


@router.get("/events", response_model=ReviewQueuePage, tags=["events"])
def list_review_queue(
    status: ReviewQueueStatus = Query(default="pending"),
    before_id: int | None = Query(default=None, gt=0),
    limit: int = Query(default=20, ge=1, le=50),
    user: dict = Depends(require_organization),
):
    """İşletmenin olaylarını inceleme durumuna göre en yenisinden başlayarak sayfalar."""
    organization_id = user["organization_id"]
    query = """
        SELECT e.id, e.organization_id, e.analysis_id, e.video_id, e.zone_id, e.track_id,
               e.event_type, e.started_at_s, e.ended_at_s, e.evidence_timestamp_s,
               e.confidence, e.metadata, e.review_status, e.review_note, e.reviewed_at,
               e.created_at, v.filename AS video_name, z.name AS zone_name,
               a.status AS analysis_status
        FROM events e
        JOIN analyses a ON a.id = e.analysis_id AND a.video_id = e.video_id
        JOIN videos v ON v.id = a.video_id
        LEFT JOIN zones z ON z.id = e.zone_id AND z.video_id = v.id
        WHERE v.organization_id = %s AND e.organization_id = %s
    """
    params: list = [organization_id, organization_id]
    if status == "pending":
        query += " AND e.review_status IS NULL"
    elif status in {"confirmed", "false_positive"}:
        query += " AND e.review_status = %s"
        params.append(status)
    if before_id is not None:
        query += " AND e.id < %s"
        params.append(before_id)
    query += " ORDER BY e.id DESC LIMIT %s"
    params.append(limit + 1)

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(query, params)
            rows = cur.fetchall()
            cur.execute(
                """
                SELECT COUNT(*) AS total
                FROM events e
                JOIN analyses a ON a.id = e.analysis_id AND a.video_id = e.video_id
                JOIN videos v ON v.id = a.video_id
                WHERE v.organization_id = %s AND e.organization_id = %s
                      AND e.review_status IS NULL
                """,
                (organization_id, organization_id),
            )
            pending_count = cur.fetchone()["total"]

    return {
        "items": rows[:limit],
        "pending_count": pending_count,
        "next_before_id": rows[limit - 1]["id"] if len(rows) > limit else None,
    }


@router.put("/events/{event_id}/review", response_model=EventResponse, tags=["events"])
def review_event(event_id: int, payload: EventReview, user: dict = Depends(require_reviewer)):
    """Yerel prototipte olayın değerlendirmesini kaydeder veya günceller."""
    note = payload.note.strip()
    if len(note) > 1000:
        raise HTTPException(status_code=422, detail="İnceleme notu en fazla 1000 karakter olabilir.")
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """UPDATE events SET review_status = %s, review_note = %s, reviewed_at = NOW()
                   WHERE id = %s AND organization_id = %s
                   RETURNING id, organization_id, analysis_id, video_id, zone_id, track_id,
                             event_type, started_at_s, ended_at_s, evidence_timestamp_s,
                             confidence, metadata, review_status, review_note, reviewed_at, created_at""",
                (payload.decision, note, event_id, user["organization_id"]),
            )
            event = cur.fetchone()
            if event is None:
                raise HTTPException(status_code=404, detail="Olay bulunamadı.")
        conn.commit()
    return event


@router.get("/events/{event_id}/improvement", response_model=EventImprovementResponse | None, tags=["events"])
def get_event_improvement(event_id: int, user: dict = Depends(require_organization)):
    """Yetkili işletme kullanıcısına olayın İSG iyileştirme kaydını döndürür."""
    organization_id = user["organization_id"]
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                "SELECT id FROM events WHERE id = %s AND organization_id = %s",
                (event_id, organization_id),
            )
            if cur.fetchone() is None:
                raise HTTPException(status_code=404, detail="Olay bulunamadı.")
            cur.execute(
                """SELECT event_id, organization_id, created_by, finding, action_taken,
                          implemented_on, created_at, updated_at
                   FROM event_improvements
                   WHERE event_id = %s AND organization_id = %s""",
                (event_id, organization_id),
            )
            return cur.fetchone()


@router.put("/events/{event_id}/improvement", response_model=EventImprovementResponse, tags=["events"])
def upsert_event_improvement(
    event_id: int,
    payload: EventImprovementUpsert,
    user: dict = Depends(require_reviewer),
):
    """Olay inceleyicisinin doğrulanmış olaya İSG iyileştirme kaydı eklemesini sağlar."""
    organization_id = user["organization_id"]
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                "SELECT id, review_status FROM events WHERE id = %s AND organization_id = %s",
                (event_id, organization_id),
            )
            event = cur.fetchone()
            if event is None:
                raise HTTPException(status_code=404, detail="Olay bulunamadı.")
            if event["review_status"] != "confirmed":
                raise HTTPException(
                    status_code=422,
                    detail="İyileştirme kaydı yalnızca doğrulanmış olaylara eklenebilir.",
                )
            cur.execute(
                """INSERT INTO event_improvements
                   (event_id, organization_id, created_by, finding, action_taken, implemented_on)
                   VALUES (%s, %s, %s, %s, %s, %s)
                   ON CONFLICT (event_id) DO UPDATE
                   SET finding = EXCLUDED.finding,
                       action_taken = EXCLUDED.action_taken,
                       implemented_on = EXCLUDED.implemented_on,
                       updated_at = NOW()
                   RETURNING event_id, organization_id, created_by, finding, action_taken,
                             implemented_on, created_at, updated_at""",
                (
                    event_id, organization_id, user.get("id"),
                    payload.finding, payload.action_taken, payload.implemented_on,
                ),
            )
            improvement = cur.fetchone()
        conn.commit()
    return improvement


@router.get("/events/{event_id}/evidence", tags=["events"])
def get_event_evidence(event_id: int, user: dict = Depends(require_organization)):
    """Belirtilen olayın kanıt görselini (evidence_path) dosya olarak döndürür."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                "SELECT evidence_path FROM events WHERE id = %s AND organization_id = %s",
                (event_id, user["organization_id"]),
            )
            event = cur.fetchone()

    if event is None:
        raise HTTPException(status_code=404, detail="Olay bulunamadı.")

    if not event["evidence_path"]:
        raise HTTPException(status_code=404, detail="Bu olay için kanıt dosyası yok.")

    evidence_file = Path(event["evidence_path"])
    if not evidence_file.exists():
        raise HTTPException(status_code=404, detail="Kanıt dosyası diskte bulunamadı.")

    return FileResponse(path=evidence_file, headers={"Cache-Control": "private, no-store"})
