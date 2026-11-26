"""Analiz (Analysis) ve Olay (Event) API'leri için Pydantic şemaları."""

from datetime import datetime
from typing import Any
from pydantic import BaseModel

class AnalysisCreate(BaseModel):
    """POST /api/analyses isteğinde frontend'den beklenen gövde."""

    video_id: int
    
class AnalysisResponse(BaseModel):
    """Bir analiz işinin durumunu ve zaman bilgilerini döndürür."""

    id: int
    video_id: int
    status: str                     # pending, running, completed, failed
    error_message: str | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
    created_at: datetime


class EventResponse(BaseModel):
    """Analiz sırasında yakalanan tek bir ihlal/olay kaydını döndürür."""

    id: int
    analysis_id: int
    video_id: int
    zone_id: int | None = None
    event_type: str                 # örn. baret_yok, yasakli_bolge
    timestamp_sec: float            # Olayın videodaki saniyesi
    confidence: float | None = None # Model güven skoru (0.0 - 1.0)
    evidence_path: str | None = None
    # dict[str, Any]: PostgreSQL'deki JSONB metadata alanını esnek sözlük olarak karşılar
    metadata: dict[str, Any] | None = None
    created_at: datetime