"""Analiz (Analysis) ve Olay (Event) API'leri için Pydantic şemaları."""

from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel

AnalysisStatus = Literal["queued", "running", "completed", "failed", "cancelled"]


class AnalysisCreate(BaseModel):
    """POST /api/analyses isteğinde frontend'den beklenen gövde."""

    video_id: int


class AnalysisResponse(BaseModel):
    """Bir analiz işinin durumunu ve zaman bilgilerini döndürür."""

    id: int
    video_id: int
    status: AnalysisStatus          # queued, running, completed, failed, cancelled
    error_message: str | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
    created_at: datetime


class EventResponse(BaseModel):
    """Analiz sırasında yakalanan tek bir ihlal/olay kaydını döndürür."""

    id: int
    organization_id: int | None = None
    analysis_id: int
    video_id: int
    zone_id: int | None = None
    track_id: int | None = None
    event_type: str                             # örn. restricted_entry
    started_at_s: float                         # Olayın videodaki başlangıç saniyesi
    ended_at_s: float | None = None             # Olayın videodaki bitiş saniyesi
    evidence_timestamp_s: float | None = None   # Kanıt karesinin videodaki saniyesi
    confidence: float | None = None             # Model güven skoru (0.0 - 1.0)
    evidence_path: str | None = None
    # dict[str, Any]: PostgreSQL'deki JSONB metadata alanını esnek sözlük olarak karşılar
    metadata: dict[str, Any] | None = None
    created_at: datetime