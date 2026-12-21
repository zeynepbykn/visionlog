"""Bölgedeki toplam kişi sayısından kapasite olayları üretir."""

from dataclasses import dataclass
from typing import Any


@dataclass
class _CapacityWindow:
    started_at_s: float
    consecutive_frames: int = 0
    event: dict[str, Any] | None = None


class CapacityEngine:
    def __init__(
        self, analysis_id: int, organization_id: int, video_id: int,
        max_people: int, min_consecutive_frames: int,
    ) -> None:
        self.analysis_id = analysis_id
        self.organization_id = organization_id
        self.video_id = video_id
        self.max_people = max_people
        self.min_consecutive_frames = min_consecutive_frames
        self._windows: dict[int, _CapacityWindow] = {}

    def process_frame(self, frame_result: dict[str, Any]) -> list[dict[str, Any]]:
        zone_id = frame_result["zone_id"]
        timestamp_s = frame_result["timestamp_s"]
        person_count = frame_result["person_count"]

        if person_count <= self.max_people:
            window = self._windows.pop(zone_id, None)
            if window is None or window.event is None:
                return []
            return [{**window.event, "ended_at_s": timestamp_s}]

        window = self._windows.setdefault(zone_id, _CapacityWindow(started_at_s=timestamp_s))
        window.consecutive_frames += 1
        if window.event is not None or window.consecutive_frames < self.min_consecutive_frames:
            return []

        window.event = {
            "analysis_id": self.analysis_id,
            "organization_id": self.organization_id,
            "video_id": self.video_id,
            "zone_id": zone_id,
            "track_id": None,
            "event_type": "capacity_exceeded",
            "started_at_s": window.started_at_s,
            "ended_at_s": None,
            "evidence_timestamp_s": timestamp_s,
            "metadata": {"person_count": person_count, "max_people": self.max_people},
        }
        return [window.event]

    def get_events(self) -> list[dict[str, Any]]:
        # Yalnızca video sonunda kapanması gereken olayları döndürür.
        return [window.event for window in self._windows.values() if window.event is not None]
