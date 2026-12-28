"""Doğrulanan olaylara bağlanan İSG iyileştirme kaydı şemaları."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, field_validator


class EventImprovementUpsert(BaseModel):
    """Olay inceleyicisinin doğrulanan olaya kaydettiği saha bulgusu ve önlem."""

    model_config = ConfigDict(extra="forbid")

    finding: str
    action_taken: str
    implemented_on: date | None = None

    @field_validator("finding", "action_taken")
    @classmethod
    def validate_non_empty_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Bu alan boş bırakılamaz.")
        if len(cleaned) > 1000:
            raise ValueError("Metin en fazla 1000 karakter olabilir.")
        return cleaned


class EventImprovementResponse(BaseModel):
    """Kaydedilmiş İSG iyileştirme kaydının API yanıtı."""

    event_id: int
    organization_id: int
    created_by: int | None = None
    finding: str
    action_taken: str
    implemented_on: date | None = None
    created_at: datetime
    updated_at: datetime
