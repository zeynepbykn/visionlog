"""Yasak bölgeye giriş (restricted_entry) için zamansal olay motoru.

docs/contracts.md sözleşmesindeki bölge sonucu zarfını alır ve
tekrar etmeyen olay kayıtları üretir.
"""

from dataclasses import dataclass
from math import isfinite
from typing import Any, Optional

# İleride test sonuçlarına göre güncellenebilecek varsayılan eşikler
DEFAULT_MIN_CONSECUTIVE_FRAMES = 3
DEFAULT_MISSING_TIMEOUT_S = 2.0
DEFAULT_MIN_OUTSIDE_S = 0.5
EVENT_TYPE_RESTRICTED_ENTRY = "restricted_entry"


@dataclass
class _TrackMemory:
    first_seen_s: float
    last_seen_in_zone_s: float
    consecutive_frames: int = 1
    active_event: Optional[dict[str, Any]] = None
    outside_since_s: Optional[float] = None


class EventEngine:
    def __init__(
        self,
        analysis_id: int,
        organization_id: int,
        video_id: int,
        min_consecutive_frames: int = DEFAULT_MIN_CONSECUTIVE_FRAMES,
        missing_timeout_s: float = DEFAULT_MISSING_TIMEOUT_S,
        min_outside_s: float = DEFAULT_MIN_OUTSIDE_S,
    ) -> None:
        if min_consecutive_frames < 1:
            raise ValueError("min_consecutive_frames en az 1 olmalıdır")
        if not isfinite(missing_timeout_s) or missing_timeout_s < 0:
            raise ValueError("missing_timeout_s 0 veya daha büyük sonlu bir sayı olmalıdır")
        if not isfinite(min_outside_s) or min_outside_s < 0:
            raise ValueError("min_outside_s 0 veya daha büyük sonlu bir sayı olmalıdır")

        self.analysis_id = analysis_id
        self.organization_id = organization_id
        self.video_id = video_id
        self.min_consecutive_frames = min_consecutive_frames
        self.missing_timeout_s = float(missing_timeout_s)
        self.min_outside_s = float(min_outside_s)

        self._tracks: dict[tuple[int, int], _TrackMemory] = {}
        self._events: list[dict[str, Any]] = []
        self._last_timestamp_s: Optional[float] = None

    def process_frame(self, frame_result: dict[str, Any]) -> list[dict[str, Any]]:
        if frame_result["analysis_id"] != self.analysis_id:
            raise ValueError(
                f"analysis_id uyuşmuyor: beklenen {self.analysis_id}, "
                f"gelen {frame_result['analysis_id']}"
            )

        timestamp_s = float(frame_result["timestamp_s"])
        if not isfinite(timestamp_s) or timestamp_s < 0:
            raise ValueError("timestamp_s 0 veya daha büyük sonlu bir sayı olmalıdır")
        if self._last_timestamp_s is not None and timestamp_s < self._last_timestamp_s:
            raise ValueError("timestamp_s kareler arasında geriye gidemez")
        self._last_timestamp_s = timestamp_s

        zone_id = int(frame_result["zone_id"])
        track_states = frame_result.get("track_states", [])

        changed_events: list[dict[str, Any]] = []
        seen_track_ids: set[int] = set()

        for state in track_states:
            track_id = state.get("track_id")
            if track_id is None:
                continue  # Kimliksiz tespitler süreklilik olayına dahil edilmez
            if track_id < 0:
                raise ValueError("Geçersiz track_id: negatif değer yerine null kullanılmalıdır")

            in_zone = bool(state.get("in_zone", False))
            key = (zone_id, track_id)
            seen_track_ids.add(track_id)

            if in_zone:
                mem = self._tracks.get(key)
                if mem is None:
                    mem = _TrackMemory(
                        first_seen_s=timestamp_s,
                        last_seen_in_zone_s=timestamp_s,
                        consecutive_frames=1,
                    )
                    self._tracks[key] = mem
                else:
                    mem.last_seen_in_zone_s = timestamp_s
                    mem.consecutive_frames += 1
                    mem.outside_since_s = None

                if (
                    mem.active_event is None
                    and mem.consecutive_frames >= self.min_consecutive_frames
                ):
                    event = self._build_event(
                        zone_id=zone_id,
                        track_id=track_id,
                        started_at_s=mem.first_seen_s,
                        evidence_timestamp_s=timestamp_s,
                    )
                    mem.active_event = event
                    self._events.append(event)
                    changed_events.append(event)
            else:
                mem = self._tracks.get(key)
                if mem is None:
                    continue
                if mem.active_event is None:
                    del self._tracks[key]
                elif mem.outside_since_s is None:
                    mem.outside_since_s = timestamp_s
                    if self.min_outside_s == 0:
                        mem.active_event["ended_at_s"] = timestamp_s
                        changed_events.append(mem.active_event)
                        del self._tracks[key]
                elif timestamp_s - mem.outside_since_s >= self.min_outside_s:
                    mem.active_event["ended_at_s"] = mem.outside_since_s
                    changed_events.append(mem.active_event)
                    del self._tracks[key]

        # Bu karede görünmeyen (takip kaybı) kayıtları kontrol et
        keys_to_remove: list[tuple[int, int]] = []
        for key, mem in self._tracks.items():
            mem_zone_id, mem_track_id = key
            if mem_zone_id != zone_id or mem_track_id in seen_track_ids:
                continue

            if mem.active_event is None:
                keys_to_remove.append(key)
            elif (timestamp_s - mem.last_seen_in_zone_s) >= self.missing_timeout_s:
                mem.active_event["ended_at_s"] = mem.last_seen_in_zone_s
                changed_events.append(mem.active_event)
                keys_to_remove.append(key)

        for key in keys_to_remove:
            del self._tracks[key]

        return changed_events

    def _build_event(
        self,
        zone_id: int,
        track_id: int,
        started_at_s: float,
        evidence_timestamp_s: float,
    ) -> dict[str, Any]:
        return {
            "analysis_id": self.analysis_id,
            "organization_id": self.organization_id,
            "video_id": self.video_id,
            "zone_id": zone_id,
            "track_id": track_id,
            "event_type": EVENT_TYPE_RESTRICTED_ENTRY,
            "started_at_s": started_at_s,
            "ended_at_s": None,
            "evidence_timestamp_s": evidence_timestamp_s,
            "evidence_path": None,
        }

    def get_events(self) -> list[dict[str, Any]]:
        return list(self._events)
