"""Sahte karelerle gerçek PostgreSQL olay ve kanıt kayıt akışı."""

from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient
import pytest

from app.auth import require_user
from psycopg.rows import dict_row

from app.db.database import get_connection
from app.main import app
from app.worker import runner


client = TestClient(app)


@pytest.fixture(autouse=True)
def existing_flow_user():
    app.dependency_overrides[require_user] = lambda: {"id": 1, "role": "business_admin", "organization_id": 1}
    yield
    app.dependency_overrides.pop(require_user, None)


class FakeTracker:
    def analyze_video(self, *, video_path, analysis_id, on_frame_processed, collect_frames):
        assert Path(video_path).exists()
        assert collect_frames is False
        frame = np.zeros((64, 64, 3), dtype=np.uint8)
        for index, in_zone in enumerate([True, True, True, False, False] + [False] * 7):
            if index == 10:
                # Worker hâlâ çalışırken ilk grup API üzerinden okunabilmelidir.
                partial = client.get(f"/api/analyses/{analysis_id}/frames?after_frame_index=-1")
                assert [item["frame_index"] for item in partial.json()] == list(range(10))
                assert client.get(f"/api/analyses/{analysis_id}").json()["status"] == "running"
            on_frame_processed(
                {
                    "analysis_id": analysis_id,
                    "frame_index": index,
                    "timestamp_s": float(index),
                    "tracks": [{
                        "track_id": 4,
                        "bbox_xyxy": [0.2, 0.2, 0.4, 0.8] if in_zone else [0.7, 0.2, 0.9, 0.8],
                        "helmet_status": "unknown",
                    }],
                },
                frame,
            )


def test_first_flow_persists_one_event_and_serves_evidence(monkeypatch, tmp_path, mp4_bytes):
    monkeypatch.setenv("STORAGE_DIR", str(tmp_path))
    uploaded = client.post(
        "/api/videos",
        files={"file": ("fake.mp4", mp4_bytes, "video/mp4")},
    )
    assert uploaded.status_code == 201
    video_id = uploaded.json()["id"]
    saved_video_path = None
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT file_path FROM videos WHERE id = %s", (video_id,))
                saved_video_path = Path(cur.fetchone()[0])

        zone = client.post(
            f"/api/videos/{video_id}/zones",
            json={"name": "Yasak alan", "points": [[0.1, 0.1], [0.5, 0.1], [0.5, 0.9], [0.1, 0.9]]},
        )
        assert zone.status_code == 201

        # Aynı alan ikinci kez kaydedilse bile yalnızca seçilen bölge işlenmeli.
        other = client.post(
            f"/api/videos/{video_id}/zones",
            json={"name": "Diğer bölge", "points": zone.json()["points"]},
        )
        assert other.status_code == 201
        payload = {"video_id": video_id, "zone_id": zone.json()["id"]}
        created = client.post("/api/analyses", json=payload)
        assert created.status_code == 201
        analysis_id = created.json()["id"]
        settings_url = f"/api/videos/{video_id}/zones/{zone.json()['id']}/restricted-entry"
        defaults = {"min_consecutive_frames": 3, "missing_timeout_s": 2.0, "min_outside_s": 0.5}
        assert client.get(settings_url).json() == defaults
        for invalid in [
            {"min_consecutive_frames": 0}, {"min_consecutive_frames": 1.5},
            {"missing_timeout_s": -1}, {"min_outside_s": -1},
        ]:
            assert client.put(settings_url, json={**defaults, **invalid}).status_code == 422
        assert client.put(
            settings_url,
            content='{"min_consecutive_frames":3,"missing_timeout_s":1e309,"min_outside_s":0.5}',
            headers={"Content-Type": "application/json"},
        ).status_code == 422
        # Kuyruktaki analiz, bölge ayarları değişse bile ilk eşikleri kullanmalıdır.
        stricter = {"min_consecutive_frames": 20, "missing_timeout_s": 1.25, "min_outside_s": 0}
        saved = client.put(settings_url, json=stricter)
        assert saved.status_code == 200
        assert client.get(settings_url).json() == stricter

        with runner.claim_queued_analysis(analysis_id) as claimed:
            assert claimed == {
                "id": analysis_id, **payload, "rule_type": "restricted_entry",
                "rule_settings": {"min_consecutive_frames": 3, "missing_timeout_s": 2.0, "min_outside_s": 0.5},
            }
            runner.run_analysis(claimed, tracker_factory=FakeTracker)
            runner.update_analysis_status(analysis_id, "completed")

        status = client.get(f"/api/analyses/{analysis_id}")
        assert status.status_code == 200
        assert status.json()["status"] == "completed"
        frame_records = client.get(f"/api/analyses/{analysis_id}/frames")
        assert frame_records.status_code == 200
        assert len(frame_records.json()) == 12
        assert frame_records.json()[0]["detections"][0]["track_id"] == 4
        newer_frames = client.get(f"/api/analyses/{analysis_id}/frames?after_frame_index=2")
        assert [item["frame_index"] for item in newer_frames.json()] == list(range(3, 12))
        assert client.get(f"/api/analyses/{analysis_id}/frames?after_frame_index=-2").status_code == 422
        events = client.get(f"/api/analyses/{analysis_id}/events")
        assert events.status_code == 200
        assert len(events.json()) == 1
        event = events.json()[0]
        assert (event["zone_id"], event["track_id"], event["started_at_s"], event["ended_at_s"]) == (
            zone.json()["id"], 4, 0.0, 3.0,
        )
        assert event["metadata"]["detections"][0] == {
            "track_id": 4, "bbox_xyxy": [0.2, 0.2, 0.4, 0.8], "in_zone": True,
        }
        evidence = client.get(f"/api/events/{event['id']}/evidence")
        assert evidence.status_code == 200
        assert evidence.headers["content-type"] == "image/jpeg"
        assert evidence.content.startswith(b"\xff\xd8")
        # Oluşturma yetkisi yöneticide, değerlendirme yetkisi Olay İnceleyicisindedir.
        app.dependency_overrides[require_user] = lambda: {"id": 2, "role": "event_reviewer", "organization_id": 1}
        reviewed = client.put(
            f"/api/events/{event['id']}/review",
            json={"decision": "false_positive", "note": "Bölge sınırı kontrol edildi"},
        )
        assert reviewed.status_code == 200
        assert reviewed.json()["review_status"] == "false_positive"
        assert reviewed.json()["review_note"] == "Bölge sınırı kontrol edildi"
        listed = client.get(f"/api/analyses/{analysis_id}/events")
        assert listed.json()[0]["review_status"] == "false_positive"
        assert client.put(
            f"/api/events/{event['id']}/review", json={"decision": "invalid"},
        ).status_code == 422
    finally:
        with get_connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute("DELETE FROM videos WHERE id = %s", (video_id,))
            conn.commit()
        if saved_video_path is not None:
            saved_video_path.unlink(missing_ok=True)


@pytest.mark.parametrize("trigger", ["status", "new_job", "worker"])
def test_interrupted_worker_releases_analysis(trigger):
    with get_connection() as conn:
        video_id = conn.execute(
            "INSERT INTO videos (organization_id, filename, file_path) VALUES (1, 'test.mp4', 'test.mp4') RETURNING id"
        ).fetchone()[0]
        zone_id = conn.execute(
            """INSERT INTO zones (video_id, name, points)
               VALUES (%s, 'Test', '[[0,0],[1,0],[1,1]]') RETURNING id""", (video_id,)
        ).fetchone()[0]
    payload = {"video_id": video_id, "zone_id": zone_id}
    try:
        created = client.post("/api/analyses", json=payload)
        assert created.status_code == 201
        job_id = created.json()["id"]
        url = f"/api/analyses/{job_id}"
        with runner.claim_queued_analysis(job_id) as job:
            assert job["id"] == job_id
            with runner.claim_queued_analysis(job_id) as second:
                assert second is None
            assert client.get(url).json()["status"] == "running"
            assert client.post("/api/analyses", json=payload).status_code == 409
            # İş bitmeden oturumu kapatarak worker kesintisini canlandır.
        if trigger == "new_job":
            assert client.post("/api/analyses", json=payload).status_code == 201
        elif trigger == "worker":
            with runner.claim_queued_analysis(job_id) as retry:
                assert retry is None
            with get_connection() as conn:
                assert conn.execute("SELECT status FROM analyses WHERE id = %s", (job_id,)).fetchone()[0] == "failed"
        result = client.get(url).json()
        assert result["status"] == "failed"
        assert result["finished_at"] and result["error_message"]
        if trigger != "new_job":
            assert client.post("/api/analyses", json=payload).status_code == 201
    finally:
        with get_connection() as conn:
            conn.execute("DELETE FROM videos WHERE id = %s", (video_id,))


@pytest.mark.parametrize("running", [False, True])
def test_cancel_analysis_preserves_existing_events(running, monkeypatch, tmp_path):
    from itertools import count
    from types import SimpleNamespace

    monkeypatch.setenv("STORAGE_DIR", str(tmp_path))
    with get_connection() as conn:
        video_id = conn.execute(
            "INSERT INTO videos (organization_id, filename, file_path) VALUES (1, 'cancel.mp4', 'cancel.mp4') RETURNING id"
        ).fetchone()[0]
        zone_id = conn.execute(
            """INSERT INTO zones (video_id, name, points)
               VALUES (%s, 'Test', '[[0,0],[1,0],[1,1],[0,1]]') RETURNING id""", (video_id,)
        ).fetchone()[0]
    try:
        result = client.post("/api/analyses", json={"video_id": video_id, "zone_id": zone_id})
        assert result.status_code == 201
        job_id = result.json()["id"]
        url = f"/api/analyses/{job_id}"
        active = client.get("/api/analyses/active").json()
        assert (active["id"], active["status"], active["video_name"]) == (job_id, "queued", "cancel.mp4")

        if running:
            class StoppableTracker:
                def analyze_video(self, *, video_path, analysis_id, on_frame_processed, collect_frames):
                    for index in range(4):
                        if index == 3:
                            response = client.post(url + "/cancel")
                            assert response.status_code == 200
                            assert response.json()["status"] == "running"
                            assert response.json()["cancel_requested_at"]
                            assert client.get("/api/analyses/active").json()["cancel_requested_at"]
                            assert client.post("/api/analyses", json={"video_id": video_id, "zone_id": zone_id}).status_code == 409
                        on_frame_processed({
                            "analysis_id": analysis_id,
                            "frame_index": index,
                            "timestamp_s": float(index),
                            "tracks": [{"track_id": 4, "bbox_xyxy": [0.2, 0.2, 0.4, 0.8]}],
                        }, np.zeros((64, 64, 3), dtype=np.uint8))
                    pytest.fail("Worker did not stop at the next checkpoint")

            execute = runner.run_analysis
            ticks = count()
            monkeypatch.setattr(runner, "time", SimpleNamespace(monotonic=lambda: float(next(ticks))))
            monkeypatch.setattr(runner, "run_analysis", lambda job, **kwargs: execute(
                job, tracker_factory=StoppableTracker, **kwargs
            ))
            assert runner.run_once() is True
        else:
            assert client.post(url + "/cancel").json()["status"] == "cancelled"
            assert runner.run_once() is False

        result = client.get(url).json()
        assert result["status"] == "cancelled"
        assert result["finished_at"]
        cancelled = client.post(url + "/cancel").json()
        # Ayrıntı sorgusu ayrıca video ve bölge adlarını döndürür.
        assert cancelled == {key: value for key, value in result.items() if key not in {"video_name", "zone_name"}}
        assert client.get("/api/analyses/active").json() is None
        assert any(item["id"] == job_id for item in client.get("/api/analyses").json()["items"])
        if running:
            frames = client.get(url + "/frames").json()
            assert [frame["frame_index"] for frame in frames] == [0, 1, 2]
            events = client.get(url + "/events").json()
            assert len(events) == 1 and events[0]["ended_at_s"] is None
            evidence = client.get(f"/api/events/{events[0]['id']}/evidence")
            assert evidence.status_code == 200
            assert evidence.content.startswith(b"\xff\xd8")
    finally:
        with get_connection() as conn:
            conn.execute("DELETE FROM videos WHERE id = %s", (video_id,))


def test_capacity_rule_uses_saved_limit_and_counts_people_without_track_ids(monkeypatch, tmp_path):
    monkeypatch.setenv("STORAGE_DIR", str(tmp_path))
    with get_connection() as conn:
        video_id = conn.execute(
            "INSERT INTO videos (organization_id, filename, file_path) VALUES (1, 'capacity.mp4', 'capacity.mp4') RETURNING id"
        ).fetchone()[0]
        zone_id = conn.execute(
            """INSERT INTO zones (video_id, name, points)
               VALUES (%s, 'Test', '[[0,0],[1,0],[1,1],[0,1]]') RETURNING id""", (video_id,)
        ).fetchone()[0]
    settings_url = f"/api/videos/{video_id}/zones/{zone_id}/capacity"
    payload = {"video_id": video_id, "zone_id": zone_id, "rule_type": "capacity_exceeded"}
    try:
        assert client.get(settings_url).json() is None
        assert client.post("/api/analyses", json=payload).status_code == 422
        for invalid in [
            {"max_people": -1, "min_consecutive_frames": 2},
            {"max_people": 1.5, "min_consecutive_frames": 2},
            {"max_people": 1, "min_consecutive_frames": 0},
            {"max_people": 1, "min_consecutive_frames": True},
        ]:
            assert client.put(settings_url, json=invalid).status_code == 422

        settings = {"max_people": 1, "min_consecutive_frames": 2}
        assert client.put(settings_url, json=settings).json() == settings
        created = client.post("/api/analyses", json=payload)
        assert created.status_code == 201
        job_id = created.json()["id"]
        assert created.json()["rule_type"] == "capacity_exceeded"
        assert client.put(settings_url, json={**settings, "max_people": 10}).status_code == 200

        class CountTracker:
            def analyze_video(self, *, video_path, analysis_id, on_frame_processed, collect_frames):
                frame = np.zeros((64, 64, 3), dtype=np.uint8)
                for index, count in enumerate([2, 1, 2, 2, 3, 1, 2, 2]):
                    on_frame_processed({
                        "analysis_id": analysis_id,
                        "frame_index": index,
                        "timestamp_s": float(index),
                        "tracks": [
                            {"track_id": None, "bbox_xyxy": [0.1 + i * 0.2, 0.2, 0.2 + i * 0.2, 0.8]}
                            for i in range(count)
                        ],
                    }, frame)

        with runner.claim_queued_analysis(job_id) as job:
            assert job["rule_settings"] == settings
            runner.run_analysis(job, tracker_factory=CountTracker)
            runner.update_analysis_status(job_id, "completed")

        events = client.get(f"/api/analyses/{job_id}/events").json()
        assert [(event["started_at_s"], event["evidence_timestamp_s"], event["ended_at_s"]) for event in events] == [
            (2.0, 3.0, 5.0), (6.0, 7.0, 7.0),
        ]
        assert all(event["event_type"] == "capacity_exceeded" and event["track_id"] is None for event in events)
        assert events[0]["metadata"]["person_count"] == 2
        assert events[0]["metadata"]["max_people"] == 1
        assert len(events[0]["metadata"]["detections"]) == 2
        assert client.get(f"/api/events/{events[0]['id']}/evidence").status_code == 200
        assert client.get("/api/analyses").json()["items"][0]["rule_type"] == "capacity_exceeded"
    finally:
        with get_connection() as conn:
            conn.execute("DELETE FROM videos WHERE id = %s", (video_id,))
