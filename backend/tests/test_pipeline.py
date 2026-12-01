"""Takip karelerinden olay bildirimine kadar olan bağımsız entegrasyon testi."""

import pytest

from app.worker.pipeline import process_video_zones


class FakeTracker:
    def __init__(self, frames):
        self.frames = frames
        self.called = False

    def analyze_video(self, *, video_path, analysis_id, on_frame_processed, collect_frames):
        self.called = True
        assert video_path == "ornek.mp4"
        assert analysis_id == 12
        assert collect_frames is False
        for frame in self.frames:
            on_frame_processed(frame, f"ham-kare-{frame['frame_index']}")


def _frame(index, in_zone):
    bbox = [0.2, 0.2, 0.4, 0.8] if in_zone else [0.7, 0.2, 0.9, 0.8]
    return {
        "analysis_id": 12,
        "frame_index": index,
        "timestamp_s": float(index),
        "tracks": [{"track_id": 4, "bbox_xyxy": bbox, "helmet_status": "unknown"}],
    }


def test_tracker_zone_and_event_flow_preserves_start_and_close_notifications():
    tracker = FakeTracker([_frame(0, True), _frame(1, True), _frame(2, True), _frame(3, False), _frame(4, False)])
    notifications = []

    process_video_zones(
        tracker,
        video_path="ornek.mp4",
        analysis_id=12,
        organization_id=1,
        video_id=5,
        zones=[{"id": 7, "points": [[0.1, 0.1], [0.5, 0.1], [0.5, 0.9], [0.1, 0.9]]}],
        on_event=lambda event, frame: notifications.append((event, frame)),
    )

    assert tracker.called
    assert len(notifications) == 2
    started, start_frame = notifications[0]
    closed, close_frame = notifications[1]
    assert (started["analysis_id"], started["zone_id"], started["track_id"]) == (12, 7, 4)
    assert started["started_at_s"] == 0.0
    assert started["ended_at_s"] is None
    assert start_frame == "ham-kare-2"
    assert started["metadata"]["detections"] == [
        {"track_id": 4, "bbox_xyxy": [0.2, 0.2, 0.4, 0.8], "in_zone": True}
    ]
    assert closed["started_at_s"] == 0.0
    assert closed["ended_at_s"] == 3.0
    assert close_frame == "ham-kare-4"


def test_invalid_zone_is_rejected_before_video_processing():
    tracker = FakeTracker([])
    with pytest.raises(ValueError):
        process_video_zones(
            tracker,
            video_path="ornek.mp4",
            analysis_id=12,
            organization_id=1,
            video_id=5,
            zones=[{"id": 7, "points": [[0, 0], [1, 1]]}],
            on_event=lambda event, frame: None,
        )
    assert not tracker.called


def test_two_zones_keep_separate_event_identities():
    frame = {
        "analysis_id": 12,
        "timestamp_s": 0.0,
        "tracks": [
            {"track_id": 4, "bbox_xyxy": [0.1, 0.2, 0.3, 0.8], "helmet_status": "unknown"},
            {"track_id": 5, "bbox_xyxy": [0.7, 0.2, 0.9, 0.8], "helmet_status": "unknown"},
        ],
    }
    frames = [{**frame, "frame_index": index, "timestamp_s": float(index)} for index in range(3)]
    notifications = []

    process_video_zones(
        FakeTracker(frames),
        video_path="ornek.mp4",
        analysis_id=12,
        organization_id=1,
        video_id=5,
        zones=[
            {"id": 7, "points": [[0.0, 0.0], [0.4, 0.0], [0.4, 1.0], [0.0, 1.0]]},
            {"id": 8, "points": [[0.6, 0.0], [1.0, 0.0], [1.0, 1.0], [0.6, 1.0]]},
        ],
        on_event=lambda event, raw_frame: notifications.append(event),
    )

    assert {(event["zone_id"], event["track_id"]) for event in notifications} == {(7, 4), (8, 5)}
    assert len(notifications) == 4  # İki başlangıç ve video sonunda iki kapanış.
    assert sorted(event["ended_at_s"] for event in notifications if event["ended_at_s"] is not None) == [2.0, 2.0]
