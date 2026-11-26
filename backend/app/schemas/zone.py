"""Bölge (Zone) API'si için Pydantic giriş/çıkış şemaları."""

from datetime import datetime
from pydantic import BaseModel, Field


class ZoneCreate(BaseModel):
    """Frontend'den yeni bölge oluştururken beklenen JSON formatı."""

    # min_length=1: Boş isim gönderilmesini engeller
    name: str = Field(..., min_length=1)
    # Poligon çizmek için en az 3 köşe noktası ([x, y]) gerekir
    points: list[list[float]] = Field(..., min_length=3)


class ZoneResponse(BaseModel):
    """API'nin istemciye döndüreceği standart bölge formatı."""

    id: int
    video_id: int
    name: str
    points: list[list[float]]
    created_at: datetime