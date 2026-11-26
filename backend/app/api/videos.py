"""Video yükleme ve listeleme endpoint'leri (/api/videos)."""

import os
import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from psycopg.rows import dict_row

from app.db.database import get_connection
from app.schemas.video import VideoResponse

# APIRouter(prefix="/api/videos"): Tüm rotaları main.py içine yığmak yerine
# modüler tutar ve bu dosyadaki her rotanın başına otomatik "/api/videos" ekler.
router = APIRouter(prefix="/api/videos", tags=["videos"])

# .env içindeki STORAGE_DIR yolunu okur (yoksa ../storage kullanır)
STORAGE_DIR = Path(os.getenv("STORAGE_DIR", "../storage")).resolve()
VIDEOS_DIR = STORAGE_DIR / "videos"


@router.post("", response_model=VideoResponse, status_code=201)
def upload_video(file: UploadFile = File(...)):
    """Yeni video yükler, storage/videos/ klasörüne kaydeder ve DB'ye yazar."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="Dosya adı boş olamaz.")

    # storage/videos klasörü yoksa otomatik oluşturur
    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)

    # uuid.uuid4().hex: İki kişi de aynı isimle (örn. test.mp4) dosya yüklerse
    # benzersiz bir ön ek ekleyerek dosyaların birbirinin üzerine yazılmasını engeller.
    safe_name = f"{uuid.uuid4().hex}_{Path(file.filename).name}"
    saved_path = VIDEOS_DIR / safe_name

    # Yüklenen videoyu diske kopyalar
    with saved_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    with get_connection() as conn:
        # dict_row: PostgreSQL'den gelen satırı tuple yerine sözlük
        # ({"id": 1, "filename": "..."}) olarak döndürür; böylece VideoResponse
        # şemasıyla doğrudan eşleşir.
        with conn.cursor(row_factory=dict_row) as cur:
            # RETURNING ...: INSERT işleminden hemen sonra veritabanının ürettiği
            # id ve created_at gibi değerleri ikinci bir sorguya gerek kalmadan tek sorguda geri alır.
            cur.execute(
                """
                INSERT INTO videos (filename, file_path, status)
                VALUES (%s, %s, 'uploaded')
                RETURNING id, filename, file_path, preview_path, status, created_at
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
        # dict_row: Dönen her satırı VideoResponse şemasına uyumlu sözlük formatında alır.
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT id, filename, file_path, preview_path, status, created_at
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
                SELECT id, filename, file_path, preview_path, status, created_at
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