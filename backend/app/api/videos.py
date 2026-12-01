"""Video yükleme ve listeleme endpoint'leri (/api/videos)."""

import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from psycopg.rows import dict_row

from app.config import get_storage_dir
from app.db.database import get_connection
from app.auth import require_editor, require_user
from app.schemas.video import VideoResponse

router = APIRouter(prefix="/api/videos", tags=["videos"], dependencies=[Depends(require_user)])

# API ve worker aynı depolama dizinini kullanır.
STORAGE_DIR = get_storage_dir()
VIDEOS_DIR = STORAGE_DIR / "videos"


@router.post("", response_model=VideoResponse, status_code=201, dependencies=[Depends(require_editor)])
def upload_video(file: UploadFile = File(...)):
    """Yeni video yükler, storage/videos/ klasörüne kaydeder ve DB'ye yazar."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="Dosya adı boş olamaz.")

    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)

    safe_name = f"{uuid.uuid4().hex}_{Path(file.filename).name}"
    saved_path = VIDEOS_DIR / safe_name

    with saved_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                INSERT INTO videos (filename, file_path, status)
                VALUES (%s, %s, 'uploaded')
                RETURNING id, filename, status, created_at
                """,
                (file.filename, str(saved_path)),
            )
            video = cur.fetchone()
        conn.commit()

    return video


@router.get("", response_model=list[VideoResponse])
def list_videos():
    """Yüklenen tüm videoları en yeniden eskiye doğru listeler."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT id, filename, status, created_at
                FROM videos
                ORDER BY created_at DESC
                """
            )
            return cur.fetchall()


@router.get("/{video_id}", response_model=VideoResponse)
def get_video(video_id: int):
    """Tek bir videonun veritabanı bilgilerini döndürür."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT id, filename, status, created_at
                FROM videos
                WHERE id = %s
                """,
                (video_id,),
            )
            video = cur.fetchone()

    if video is None:
        raise HTTPException(status_code=404, detail="Video bulunamadı.")

    return video


@router.get("/{video_id}/preview")
def get_video_preview(video_id: int):
    """Videonun önizleme görselini (preview_path) dosya olarak döndürür."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                "SELECT preview_path FROM videos WHERE id = %s",
                (video_id,),
            )
            video = cur.fetchone()

    if video is None:
        raise HTTPException(status_code=404, detail="Video bulunamadı.")

    if not video["preview_path"]:
        raise HTTPException(status_code=404, detail="Bu video için henüz önizleme oluşturulmamış.")

    preview_file = Path(video["preview_path"])
    if not preview_file.exists():
        raise HTTPException(status_code=404, detail="Önizleme dosyası diskte bulunamadı.")

    return FileResponse(path=preview_file)
