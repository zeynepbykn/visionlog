"""Worker'ın olay kaydı ve analiz durumu davranışı."""

from contextlib import nullcontext

import pytest

from app.worker import runner


def _event(ended_at_s=None):
    return {
        "analysis_id": 12,
        "organization_id": 1,
        "video_id": 5,
        "zone_id": 7,
        "track_id": 4,
        "event_type": "restricted_entry",
        "started_at_s": 0.0,
        "ended_at_s": ended_at_s,
        "evidence_timestamp_s": 2.0,
    }


def test_event_sink_closes_the_row_created_for_the_same_event(monkeypatch, tmp_path):
    calls = []
    path = tmp_path / "evidence.jpg"
    monkeypatch.setattr(runner, "_write_evidence", lambda frame, analysis_id: path)
    monkeypatch.setattr(runner, "_create_event", lambda event, evidence_path: calls.append(("start", event, evidence_path)) or 42)
    monkeypatch.setattr(runner, "_close_event", lambda event_id, ended_at_s: calls.append(("close", event_id, ended_at_s)))

    sink = runner.EventSink()
    sink(_event(), "ham-kare")
    sink(_event(3.0), "son-kare")

    assert calls[0][0] == "start"
    assert calls[0][2] == path
    assert calls[1] == ("close", 42, 3.0)


def test_worker_marks_success_and_failure(monkeypatch):
    statuses = []
    monkeypatch.setattr(runner, "claim_queued_analysis", lambda: nullcontext({"id": 12, "video_id": 5, "zone_id": 7}))
    monkeypatch.setattr(runner, "update_analysis_status", lambda *args: statuses.append(args))
    monkeypatch.setattr(runner, "run_analysis", lambda analysis, **kwargs: None)
    assert runner.run_once() is True
    assert statuses == [(12, "completed")]

    def fail(analysis, **kwargs):
        raise ValueError("örnek hata")

    monkeypatch.setattr(runner, "run_analysis", fail)
    assert runner.run_once() is True
    assert statuses[-1][0:2] == (12, "failed")
    assert "örnek hata" not in statuses[-1][2]

    def interrupt(analysis, **kwargs):
        raise KeyboardInterrupt

    monkeypatch.setattr(runner, "run_analysis", interrupt)
    with pytest.raises(KeyboardInterrupt):
        runner.run_once()
    assert statuses[-1][:2] == (12, "failed")


@pytest.mark.parametrize("combined", [False, True])
def test_run_analysis_feeds_tracker_output_to_event_sink(monkeypatch, combined):
    events = []
    saved_frames = []
    frames = []
    for index, in_zone in enumerate([True, True, True, False]):
        frames.append({
            "analysis_id": 12,
            "frame_index": index,
            "timestamp_s": float(index),
            "tracks": [{
                "track_id": 4,
                "bbox_xyxy": [0.2, 0.2, 0.4, 0.8] if in_zone else [0.7, 0.2, 0.9, 0.8],
                "helmet_status": "unknown",
            }],
        })

    class FakeTracker:
        def analyze_video(self, *, video_path, analysis_id, on_frame_processed, collect_frames):
            assert (video_path, analysis_id, collect_frames) == ("ornek.mp4", 12, False)
            for frame in frames:
                on_frame_processed(frame, f"ham-kare-{frame['frame_index']}")
    monkeypatch.setattr(
        runner,
        "load_video_and_zones",
        lambda video_id, zone_id: ("ornek.mp4", 42, [{"id": 7, "points": [[0.1, 0.1], [0.5, 0.1], [0.5, 0.9], [0.1, 0.9]]}]),
    )

    class FakeFrameSink:
        def __call__(self, frame):
            saved_frames.append(frame)

        def flush(self):
            pass

    monkeypatch.setattr(runner, "FrameSink", FakeFrameSink)

    restricted = {"min_consecutive_frames": 2, "missing_timeout_s": 1.5, "min_outside_s": 0.5}
    settings = (
        {"restricted_entry": restricted, "capacity_exceeded": {"max_people": 0, "min_consecutive_frames": 2}}
        if combined else restricted
    )
    runner.run_analysis(
        {"id": 12, "video_id": 5, "zone_id": 7, "rule_type": "combined" if combined else "restricted_entry",
         "rule_settings": settings},
        tracker_factory=FakeTracker,
        on_event=lambda event, frame: events.append(event),
    )

    kinds = ["restricted_entry", "capacity_exceeded"] if combined else ["restricted_entry"]
    assert len(events) == 2 * len(kinds)
    assert all(event["organization_id"] == 42 for event in events)
    for kind in kinds:
        opened, closed = [event for event in events if event["event_type"] == kind]
        assert opened["ended_at_s"] is None
        assert opened["evidence_timestamp_s"] == 1.0
        assert closed["ended_at_s"] == 3.0
    assert len(saved_frames) == 4
