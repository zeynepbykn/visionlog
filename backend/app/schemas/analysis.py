"""Analiz (Analysis) ve Olay (Event) API'leri için Pydantic şemaları."""

from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel

from app.schemas.rule import RuleType
from app.schemas.passage import PassageConfig, PassageResult, PassageSummary

AnalysisStatus = Literal["queued", "running", "completed", "failed", "cancelled"]
ReviewQueueStatus = Literal["pending", "confirmed", "false_positive", "all"]


class AnalysisCreate(BaseModel):
    """POST /api/analyses isteğinde frontend'den beklenen gövde."""

    video_id: int
    zone_id: int
    rule_type: RuleType | None = None
    passage_config: PassageConfig | None = None


class AnalysisResponse(BaseModel):
    """Bir analiz işinin durumunu ve zaman bilgilerini döndürür."""

    id: int
    video_id: int
    zone_id: int | None = None
    rule_type: RuleType
    passage_config: PassageConfig | None = None
    passage_result: PassageResult | None = None
    status: AnalysisStatus          # queued, running, completed, failed, cancelled
    cancel_requested_at: datetime | None = None
    error_message: str | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
    created_at: datetime


class AnalysisDetailResponse(AnalysisResponse):
    video_name: str
    zone_name: str | None


class ActiveAnalysisResponse(AnalysisResponse):
    video_name: str


class AnalysisHistoryItem(BaseModel):
    passage_summary: PassageSummary | None = None
    id: int
    video_id: int
    video_name: str
    zone_name: str | None
    rule_type: RuleType
    status: Literal["completed", "failed", "cancelled"]
    created_at: datetime


class AnalysisHistoryPage(BaseModel):
    items: list[AnalysisHistoryItem]
    next_before_id: int | None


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
    # dict[str, Any]: PostgreSQL'deki JSONB metadata alanını esnek sözlük olarak karşılar
    metadata: dict[str, Any] | None = None
    review_status: Literal["confirmed", "false_positive"] | None = None
    review_note: str | None = None
    reviewed_at: datetime | None = None
    created_at: datetime


class EventReview(BaseModel):
    """Yerel prototipte bir olaya verilen insan değerlendirmesi."""

    decision: Literal["confirmed", "false_positive"]
    note: str = ""


class ReviewQueueItem(EventResponse):
    """İnceleme kuyruğunda olayla birlikte video, bölge ve analiz durumunu taşır."""

    video_name: str
    zone_name: str | None = None
    analysis_status: AnalysisStatus


class ReviewQueuePage(BaseModel):
    """İnceleme kuyruğunun sayfalanmış yanıtı."""

    items: list[ReviewQueueItem]
    pending_count: int
    next_before_id: int | None
