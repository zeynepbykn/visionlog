"""Yasak giriş kuralının kaydedilebilir eşikleri."""

from math import isfinite

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator


class RestrictedEntrySettings(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)

    min_consecutive_frames: int = Field(ge=1)
    missing_timeout_s: float = Field(ge=0)
    min_outside_s: float = Field(ge=0)

    @field_validator("min_consecutive_frames", "missing_timeout_s", "min_outside_s", mode="before")
    @classmethod
    def reject_non_finite(cls, value):
        if isinstance(value, float) and not isfinite(value):
            raise HTTPException(status_code=422, detail="Eşikler sonlu sayılar olmalıdır.")
        return value
