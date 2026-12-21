"""Bölgelere kaydedilebilen güvenlik kuralları."""

from math import isfinite
from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator


RuleType = Literal["restricted_entry", "capacity_exceeded", "combined"]


class RuleSettings(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)

    @field_validator("*", mode="before")
    @classmethod
    def reject_non_finite(cls, value):
        if isinstance(value, float) and not isfinite(value):
            raise HTTPException(status_code=422, detail="Eşikler sonlu sayılar olmalıdır.")
        return value


class RestrictedEntrySettings(RuleSettings):
    min_consecutive_frames: int = Field(ge=1)
    missing_timeout_s: float = Field(ge=0)
    min_outside_s: float = Field(ge=0)


class CapacitySettings(RuleSettings):
    max_people: int = Field(ge=0)
    min_consecutive_frames: int = Field(ge=1)


class CombinedRuleSettings(RuleSettings):
    restricted_entry: RestrictedEntrySettings
    capacity_exceeded: CapacitySettings
