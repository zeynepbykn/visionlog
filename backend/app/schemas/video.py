"""Video API'si için Pydantic giriş/çıkış şemaları."""

from datetime import datetime
from pydantic import BaseModel


class VideoResponse(BaseModel):
    """API'nin istemciye (frontend'e) döndüreceği standart video formatı."""

    id: int
    filename: str
    status: str
    created_at: datetime