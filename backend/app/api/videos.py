"""Video yükleme ve listeleme endpoint'leri (/api/videos)."""

import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from psycopg.rows import dict_row

from app.config import get_storage_dir
from app.db.database import get_connection
from app.auth import require_editor, require_organization
from app.schemas.video import VideoResponse

router = APIRouter(prefix="/api/videos", tags=["videos"])

# API ve worker aynı depolama dizinini kullanır.
STORAGE_DIR = get_storage_dir()
VIDEOS_DIR = STORAGE_DIR / "videos"


MAX_VIDEO_BYTES = 500 * 1024 * 1024


def validate_video(path: Path) -> None:
    import cv2

    with path.open("rb") as stream:
        header = stream.read(12)
    if header[4:8] != b"ftyp":
        raise HTTPException(400, "Geçerli bir MP4 dosyası seçin.")

    capture = cv2.VideoCapture(str(path))
    try:
        if not capture.isOpened() or not capture.read()[0]:
            raise HTTPException(400, "Video okunamadı. Başka bir MP4 dosyası seçin.")
    finally:
        capture.release()


@router.post("", response_model=VideoResponse, status_code=201)
def upload_video(file: UploadFile = File(...), user: dict = Depends(require_editor)):
    """Yeni video yükler, storage/videos/ klasörüne kaydeder ve DB'ye yazar."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="Dosya adı boş olamaz.")

    if Path(file.filename).suffix.lower() != ".mp4":
        raise HTTPException(400, "Yalnızca MP4 dosyası yükleyebilirsiniz.")
    if file.size is not None and file.size > MAX_VIDEO_BYTES:
        raise HTTPException(413, "Video boyutu 500 MiB sınırını aşıyor.")

    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    saved_path = VIDEOS_DIR / f"{uuid.uuid4().hex}.mp4"
    try:
        with saved_path.open("wb") as buffer:
            while chunk := file.file.read(1024 * 1024):
                if buffer.tell() + len(chunk) > MAX_VIDEO_BYTES:
                    raise HTTPException(413, "Video boyutu 500 MiB sınırını aşıyor.")
                buffer.write(chunk)
        validate_video(saved_path)

        with get_connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    """
                    INSERT INTO videos (organization_id, filename, file_path, status)
                    VALUES (%s, %s, %s, 'uploaded')
                    RETURNING id, filename, status, created_at
                    """,
                    (user["organization_id"], file.filename, str(saved_path)),
                )
                video = cur.fetchone()
            conn.commit()
    except Exception:
        saved_path.unlink(missing_ok=True)
        raise

    return video


@router.get("", response_model=list[VideoResponse])
def list_videos(user: dict = Depends(require_organization)):
    """İşletmenin videolarını en yeniden eskiye doğru listeler."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT id, filename, status, created_at
                FROM videos
                WHERE organization_id = %s
                ORDER BY created_at DESC
                """,
                (user["organization_id"],)
            )
            return cur.fetchall()


@router.get("/{video_id}", response_model=VideoResponse)
def get_video(video_id: int, user: dict = Depends(require_organization)):
    """Tek bir videonun veritabanı bilgilerini döndürür."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT id, filename, status, created_at
                FROM videos
                WHERE id = %s AND organization_id = %s
                """,
                (video_id, user["organization_id"]),
            )
            video = cur.fetchone()

    if video is None:
        raise HTTPException(status_code=404, detail="Video bulunamadı.")

    return video


@router.get("/{video_id}/preview")
def get_video_preview(video_id: int, user: dict = Depends(require_organization)):
    """Videonun önizleme görselini (preview_path) dosya olarak döndürür."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                "SELECT preview_path FROM videos WHERE id = %s AND organization_id = %s",
                (video_id, user["organization_id"]),
            )
            video = cur.fetchone()

    if video is None:
        raise HTTPException(status_code=404, detail="Video bulunamadı.")

    if not video["preview_path"]:
        raise HTTPException(status_code=404, detail="Bu video için henüz önizleme oluşturulmamış.")

    preview_file = Path(video["preview_path"])
    if not preview_file.exists():
        raise HTTPException(status_code=404, detail="Önizleme dosyası diskte bulunamadı.")

    return FileResponse(path=preview_file, headers={"Cache-Control": "private, no-store"})


@router.get("/{video_id}/content")
def get_video_content(video_id: int, user: dict = Depends(require_editor)):
    """İşletme yöneticisine kayıtlı MP4'ü, zaman atlamayı destekleyerek sunar."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT file_path FROM videos WHERE id = %s AND organization_id = %s",
            (video_id, user["organization_id"]),
        ).fetchone()

    if row is None:
        raise HTTPException(status_code=404, detail="Video bulunamadı.")

    path = Path(row[0]).resolve()
    if not path.is_relative_to(VIDEOS_DIR.resolve()) or path.suffix.lower() != ".mp4" or not path.is_file():
        raise HTTPException(status_code=404, detail="Video dosyası bulunamadı.")

    return FileResponse(
        path=path,
        media_type="video/mp4",
        headers={"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"},
    )
