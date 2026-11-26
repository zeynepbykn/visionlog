"""Video API'si için Pydantic giriş/çıkış şemaları."""
"""PostgreSQL'deki videos tablosundan dönen veriyi doğrular ve frontend'e her zaman aynı alan isimleriyle (sözleşmeye uygun) JSON olarak gönderir."""
from datetime import datetime
from pydantic import BaseModel


class VideoResponse(BaseModel):
    """API'nin istemciye (frontend'e) döndüreceği standart video formatı."""

    id: int
    filename: str
    file_path: str
    preview_path: str | None = None
    status: str
    created_at: datetime