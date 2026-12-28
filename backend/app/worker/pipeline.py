"""Kişi takibi, bölge hesabı ve olay kuralını tek kare akışında birleştirir."""

from collections.abc import Callable, Iterable, Mapping
from itertools import chain
from typing import Any

from app.rules.capacity_engine import CapacityEngine
from app.rules.event_engine import EventEngine
from app.rules.geometry import build_zone_frame_result, prepare_polygon
from app.rules.passage_counter import PassageCounter
from app.schemas.rule import CapacitySettings, CombinedRuleSettings, RestrictedEntrySettings


class AnalysisCancelled(Exception):
    """Worker kareler arasında durdurma isteğini gördü."""


def process_video_zones(
    tracker: Any,
    *,
    video_path: str,
    analysis_id: int,
    organization_id: int,
    video_id: int,
    zones: Iterable[Mapping[str, Any]],
    on_event: Callable[[dict[str, Any], Any], None],
    on_frame: Callable[[dict[str, Any]], None] | None = None,
    should_cancel: Callable[[], bool] | None = None,
    rule_settings: RestrictedEntrySettings | CapacitySettings | CombinedRuleSettings | None = None,
    passage_counter: PassageCounter | None = None,
) -> None:
    """Her kareyi bütün bölgelerde değerlendirip değişen olayları iletir.

    ``on_event`` olayın başlangıcında ve kapanışında çağrılır. Olay sözlüğü
    kopyalanır; EventEngine'in sonraki karedeki güncellemesi önceki bildirimi
    değiştirmez. Ham kare yalnızca sunucu içindeki kanıt üretimi için iletilir.
    """
    prepared_zones = [
        (int(zone["id"]), prepare_polygon(zone["points"])) for zone in zones
    ]
    if not prepared_zones:
        raise ValueError("Analiz için en az bir bölge gereklidir")

    settings = (
        (rule_settings.restricted_entry, rule_settings.capacity_exceeded)
        if isinstance(rule_settings, CombinedRuleSettings) else (rule_settings,)
    )
    engines = []
    for config in settings:
        engine_type = CapacityEngine if isinstance(config, CapacitySettings) else EventEngine
        engines.append(engine_type(
            analysis_id=analysis_id,
            organization_id=organization_id,
            video_id=video_id,
            **(config.model_dump() if config is not None else {}),
        ))
    last_timestamp_s = None
    last_frame = None

    def process_frame(frame_data: dict[str, Any], raw_frame: Any) -> None:
        nonlocal last_timestamp_s, last_frame
        if should_cancel is not None and should_cancel():
            raise AnalysisCancelled
        last_timestamp_s = frame_data["timestamp_s"]
        last_frame = raw_frame
        if passage_counter is not None:
            passage_counter.process_frame(frame_data)
        visual_detections = [
            {
                "track_id": track.get("track_id"),
                "bbox_xyxy": track["bbox_xyxy"],
                "helmet_status": track.get("helmet_status", "unknown"),
                "in_zone": False,
            }
            for track in frame_data["tracks"]
        ]
        for zone_id, polygon in prepared_zones:
            zone_result = build_zone_frame_result(frame_data, zone_id, polygon)
            for item, state in zip(visual_detections, zone_result["track_states"], strict=True):
                item["in_zone"] = item["in_zone"] or bool(state["in_zone"])
            for event in chain.from_iterable(engine.process_frame(zone_result) for engine in engines):
                notification = dict(event)
                if notification["ended_at_s"] is None:
                    # Kanıt karesindeki kutuları olayla birlikte sakla; tüm kareleri depolama.
                    notification["metadata"] = {
                        **event.get("metadata", {}),
                        "detections": [
                            {
                                "track_id": track.get("track_id"),
                                "bbox_xyxy": track["bbox_xyxy"],
                                "in_zone": bool(state["in_zone"]),
                            }
                            for track, state in zip(
                                frame_data["tracks"], zone_result["track_states"], strict=True
                            )
                        ]
                    }
                on_event(notification, raw_frame)
        if on_frame is not None:
            on_frame({
                "analysis_id": analysis_id,
                "frame_index": frame_data["frame_index"],
                "timestamp_s": frame_data["timestamp_s"],
                "detections": visual_detections,
            })

    tracker.analyze_video(
        video_path=video_path,
        analysis_id=analysis_id,
        on_frame_processed=process_frame,
        collect_frames=False,
    )

    # Video bittiğinde halen açık olan olaylar artık devam etmiyor sayılır.
    for event in chain.from_iterable(engine.get_events() for engine in engines):
        if event["ended_at_s"] is None:
            closed_event = dict(event)
            closed_event["ended_at_s"] = last_timestamp_s
            on_event(closed_event, last_frame)
