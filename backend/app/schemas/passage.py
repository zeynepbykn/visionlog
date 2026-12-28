"""Geçiş sayımı için analiz yapılandırması ve saklanan sonuç sözleşmesi."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator
from app.rules.geometry import prepare_polygon, point_in_polygon, _segments_intersect


class PassageConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    start_polygon: list[list[float]] = Field(min_length=3, max_length=100)
    destination_polygon: list[list[float]] = Field(min_length=3, max_length=100)

    @model_validator(mode="after")
    def validate_areas(self):
        a = prepare_polygon(self.start_polygon)
        b = prepare_polygon(self.destination_polygon)
        intersects = point_in_polygon(a[0], b) or point_in_polygon(b[0], a)
        intersects = intersects or any(
            _segments_intersect(p, a[(i + 1) % len(a)], q, b[(j + 1) % len(b)])
            for i, p in enumerate(a) for j, q in enumerate(b)
        )
        if intersects:
            raise ValueError("Başlangıç ve varış alanları ayrı olmalı ve birbirine değmemelidir.")
        return self


class PassageRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    track_id: int = Field(ge=0)
    start_frame: int = Field(ge=0)
    end_frame: int = Field(ge=0)
    status: Literal["completed", "returned", "uncertain"]

    @model_validator(mode="after")
    def validate_frames(self):
        if self.end_frame < self.start_frame:
            raise ValueError("Bitiş karesi başlangıç karesinden küçük olamaz.")
        return self


class PassageSummary(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    completed_count: int = Field(ge=0)
    returned_count: int = Field(ge=0)
    uncertain_count: int = Field(ge=0)
    is_partial: bool


class PassageResult(PassageSummary):
    passages: list[PassageRecord]

    @model_validator(mode="after")
    def validate_counts(self):
        for status, field in (("completed", "completed_count"), ("returned", "returned_count"), ("uncertain", "uncertain_count")):
            if getattr(self, field) != sum(p.status == status for p in self.passages):
                raise ValueError("Özet sayıları geçiş kayıtlarıyla uyuşmuyor.")
        keys = [(p.track_id, p.start_frame, p.end_frame, p.status) for p in self.passages]
        if len(keys) != len(set(keys)):
            raise ValueError("Aynı geçiş birden fazla kaydedilemez.")
        return self
