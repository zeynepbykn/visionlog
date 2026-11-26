"""Analiz başlatma, durum sorgulama ve olay listeleme endpoint'leri."""

from fastapi import APIRouter, HTTPException
from psycopg.rows import dict_row

from app.db.database import get_connection
from app.schemas.analysis import AnalysisResponse, EventResponse

# Hem /api/videos/{video_id}/analyses hem /api/analyses/{analysis_id} rotalarını
# aynı dosyada tutabilmek için prefix'i ortak kök olan "/api" yapıyoruz.
router = APIRouter(prefix="/api", tags=["analyses"])


@router.post("/videos/{video_id}/analyses", response_model=AnalysisResponse, status_code=201)
def create_analysis(video_id: int):
    """Belirtilen video için 'pending' (beklemede) durumunda yeni analiz işi açar."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            # Video veritabanında gerçekten var mı kontrol et
            cur.execute("SELECT id FROM videos WHERE id = %s", (video_id,))
            if cur.fetchone() is None:
                raise HTTPException(status_code=404, detail="Video bulunamadı.")

            # Yeni analiz kaydını oluştur ve oluşan satırı RETURNING ile geri al
            cur.execute(
                """
                INSERT INTO analyses (video_id, status)
                VALUES (%s, 'pending')
                RETURNING id, video_id, status, error_message, started_at, finished_at, created_at
                """,
                (video_id,),
            )
            analysis = cur.fetchone()
        conn.commit()

    return analysis


@router.get("/analyses/{analysis_id}", response_model=AnalysisResponse)
def get_analysis(analysis_id: int):
    """Tek bir analiz işinin güncel durumunu (pending/running/completed/failed) döndürür."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT id, video_id, status, error_message, started_at, finished_at, created_at
                FROM analyses
                WHERE id = %s
                """,
                (analysis_id,),
            )
            analysis = cur.fetchone()

    if analysis is None:
        raise HTTPException(status_code=404, detail="Analiz bulunamadı.")

    return analysis


@router.get("/analyses/{analysis_id}/events", response_model=list[EventResponse])
def list_analysis_events(analysis_id: int):
    """Belirtilen analize ait tüm olayları (ihlalleri) video zamanına göre sıralı döndürür."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT id FROM analyses WHERE id = %s", (analysis_id,))
            if cur.fetchone() is None:
                raise HTTPException(status_code=404, detail="Analiz bulunamadı.")

            # ORDER BY timestamp_sec ASC: Olayları videodaki kronolojik sırasına göre listeler
            cur.execute(
                """
                SELECT id, analysis_id, video_id, zone_id, event_type,
                       timestamp_sec, confidence, evidence_path, metadata, created_at
                FROM events
                WHERE analysis_id = %s
                ORDER BY timestamp_sec ASC, id ASC
                """,
                (analysis_id,),
            )
            return cur.fetchall()