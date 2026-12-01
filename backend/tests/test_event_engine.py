"""EventEngine (restricted_entry) birim testleri.

Testler gerçek video yerine docs/contracts.md biçimindeki örnek kare dizileriyle çalışır.
"""

import pytest

from app.rules.event_engine import EVENT_TYPE_RESTRICTED_ENTRY, EventEngine


def _frame(
    frame_index: int,
    timestamp_s: float,
    track_states: list[dict],
    analysis_id: int = 12,
    zone_id: int = 7,
) -> dict:
    person_count = sum(1 for item in track_states if item.get("in_zone"))
    return {
        "analysis_id": analysis_id,
        "frame_index": frame_index,
        "timestamp_s": timestamp_s,
        "zone_id": zone_id,
        "track_states": track_states,
        "person_count": person_count,
    }


def test_short_false_positive_does_not_create_event() -> None:
    engine = EventEngine(analysis_id=12, organization_id=1, video_id=5, min_consecutive_frames=3)

    assert engine.process_frame(_frame(0, 1.0, [{"track_id": 4, "in_zone": True}])) == []
    assert engine.process_frame(_frame(1, 1.5, [{"track_id": 4, "in_zone": True}])) == []
    assert engine.process_frame(_frame(2, 2.0, [{"track_id": 4, "in_zone": False}])) == []
    assert engine.get_events() == []


def test_single_event_created_and_not_duplicated_while_inside() -> None:
    engine = EventEngine(analysis_id=12, organization_id=1, video_id=5, min_consecutive_frames=3)

    assert engine.process_frame(_frame(0, 5.0, [{"track_id": 4, "in_zone": True}])) == []
    assert engine.process_frame(_frame(1, 5.5, [{"track_id": 4, "in_zone": True}])) == []

    started = engine.process_frame(_frame(2, 6.0, [{"track_id": 4, "in_zone": True}]))
    assert len(started) == 1
    assert started[0] == {
        "analysis_id": 12,
        "organization_id": 1,
        "video_id": 5,
        "zone_id": 7,
        "track_id": 4,
        "event_type": EVENT_TYPE_RESTRICTED_ENTRY,
        "started_at_s": 5.0,
        "ended_at_s": None,
        "evidence_timestamp_s": 6.0,
        "evidence_path": None,
    }

    # İçeride kalmaya devam ettiğinde tekrar olay üretilmemeli
    assert engine.process_frame(_frame(3, 6.5, [{"track_id": 4, "in_zone": True}])) == []
    assert len(engine.get_events()) == 1

    # Kısa süreli sınır geçişi olayı bölmez; çıkış sürerse olay kapanır.
    assert engine.process_frame(_frame(4, 7.0, [{"track_id": 4, "in_zone": False}])) == []
    ended = engine.process_frame(_frame(5, 7.5, [{"track_id": 4, "in_zone": False}]))
    assert len(ended) == 1
    assert ended[0]["ended_at_s"] == 7.0
    assert len(engine.get_events()) == 1


def test_short_outside_gap_does_not_create_a_second_event() -> None:
    engine = EventEngine(analysis_id=12, organization_id=1, video_id=5)
    for index, timestamp in enumerate([0.0, 0.04, 0.08]):
        engine.process_frame(_frame(index, timestamp, [{"track_id": 2, "in_zone": True}]))
    assert engine.process_frame(_frame(3, 0.12, [{"track_id": 2, "in_zone": False}])) == []
    assert engine.process_frame(_frame(4, 0.36, [{"track_id": 2, "in_zone": True}])) == []
    assert len(engine.get_events()) == 1

    engine.process_frame(_frame(5, 1.0, [{"track_id": 2, "in_zone": False}]))
    closed = engine.process_frame(_frame(6, 1.52, [{"track_id": 2, "in_zone": False}]))
    assert len(closed) == 1
    assert closed[0]["ended_at_s"] == 1.0


def test_temporary_tracking_loss_does_not_split_event() -> None:
    engine = EventEngine(
        analysis_id=12,
        organization_id=1,
        video_id=5,
        min_consecutive_frames=2,
        missing_timeout_s=2.0,
    )

    engine.process_frame(_frame(0, 1.0, [{"track_id": 4, "in_zone": True}]))
    engine.process_frame(_frame(1, 1.5, [{"track_id": 4, "in_zone": True}]))

    # Tolerans süresi (2.0 sn) dolmadan takip kaybı
    assert engine.process_frame(_frame(2, 2.5, [])) == []
    assert engine.get_events()[0]["ended_at_s"] is None

    # Kişi geri döndüğünde yeni olay açılmamalı
    assert engine.process_frame(_frame(3, 3.0, [{"track_id": 4, "in_zone": True}])) == []
    assert len(engine.get_events()) == 1


def test_tracking_loss_timeout_closes_event_at_last_seen_time() -> None:
    engine = EventEngine(
        analysis_id=12,
        organization_id=1,
        video_id=5,
        min_consecutive_frames=2,
        missing_timeout_s=2.0,
    )

    engine.process_frame(_frame(0, 1.0, [{"track_id": 4, "in_zone": True}]))
    engine.process_frame(_frame(1, 1.5, [{"track_id": 4, "in_zone": True}]))

    closed = engine.process_frame(_frame(2, 3.5, []))
    assert len(closed) == 1
    assert closed[0]["ended_at_s"] == 1.5


def test_null_track_id_is_ignored_and_negative_raises() -> None:
    engine = EventEngine(analysis_id=12, organization_id=1, video_id=5, min_consecutive_frames=1)

    assert engine.process_frame(_frame(0, 1.0, [{"track_id": None, "in_zone": True}])) == []
    assert engine.get_events() == []

    with pytest.raises(ValueError):
        engine.process_frame(_frame(1, 2.0, [{"track_id": -1, "in_zone": True}]))


def test_invalid_analysis_id_or_backward_timestamp_raises() -> None:
    engine = EventEngine(analysis_id=12, organization_id=1, video_id=5)

    with pytest.raises(ValueError):
        engine.process_frame(_frame(0, 1.0, [], analysis_id=99))

    engine.process_frame(_frame(0, 5.0, []))
    with pytest.raises(ValueError):
        engine.process_frame(_frame(1, 4.0, []))
