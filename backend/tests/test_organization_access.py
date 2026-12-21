from fastapi.testclient import TestClient

from app.api import videos
from app.auth import require_user
from app.db.database import get_connection
from app.main import app


def test_resources_are_scoped_to_the_signed_in_organization(tmp_path, monkeypatch, mp4_bytes):
    monkeypatch.setattr(videos, "VIDEOS_DIR", tmp_path)
    clip = tmp_path / "other.mp4"
    clip.write_bytes(mp4_bytes)
    image = tmp_path / "evidence.jpg"
    image.write_bytes(b"test evidence")
    points = [[0, 0], [1, 0], [1, 1]]
    with get_connection() as conn:
        org_id = conn.execute(
            "INSERT INTO organizations (name) VALUES ('Other organization') RETURNING id"
        ).fetchone()[0]
        video_id = conn.execute(
            """INSERT INTO videos (organization_id, filename, file_path, preview_path)
               VALUES (%s, 'other.mp4', %s, %s) RETURNING id""",
            (org_id, str(clip), str(image)),
        ).fetchone()[0]
        zone_id = conn.execute(
            """INSERT INTO zones (video_id, name, points)
               VALUES (%s, 'Other zone', '[[0,0],[1,0],[1,1]]') RETURNING id""",
            (video_id,),
        ).fetchone()[0]
        analysis_id = conn.execute(
            """INSERT INTO analyses (video_id, zone_id, status)
               VALUES (%s, %s, 'completed') RETURNING id""",
            (video_id, zone_id),
        ).fetchone()[0]
        second_analysis_id = conn.execute(
            """INSERT INTO analyses (video_id, status)
               VALUES (%s, 'failed') RETURNING id""",
            (video_id,),
        ).fetchone()[0]
        conn.execute("INSERT INTO analyses (video_id, status) VALUES (%s, 'queued')", (video_id,))
        event_id = conn.execute(
            """INSERT INTO events (organization_id, analysis_id, video_id, zone_id, event_type,
               started_at_s, evidence_path)
               VALUES (%s, %s, %s, %s, 'restricted_entry', 0, %s) RETURNING id""",
            (org_id, analysis_id, video_id, zone_id, str(image)),
        ).fetchone()[0]
        conn.execute(
            """INSERT INTO analysis_frames (analysis_id, frame_index, timestamp_s, detections)
               VALUES (%s, 0, 0, '[]')""",
            (analysis_id,),
        )

    user = {"id": 1, "role": "business_admin", "organization_id": 1}
    app.dependency_overrides[require_user] = lambda: user
    paths = [
        f"/api/videos/{video_id}",
        f"/api/videos/{video_id}/preview",
        f"/api/videos/{video_id}/zones",
        f"/api/analyses/{analysis_id}",
        f"/api/analyses/{analysis_id}/events",
        f"/api/analyses/{analysis_id}/frames",
        f"/api/events/{event_id}/evidence",
    ]
    capacity_path = f"/api/videos/{video_id}/zones/{zone_id}/capacity"
    capacity = {"max_people": 2, "min_consecutive_frames": 3}
    rule_path = f"/api/videos/{video_id}/zones/{zone_id}/restricted-entry"
    settings = {"min_consecutive_frames": 5, "missing_timeout_s": 0.5, "min_outside_s": 0.25}
    content_path = f"/api/videos/{video_id}/content"
    review_path = f"/api/events/{event_id}/review"
    decision = {"decision": "confirmed", "note": "checked"}
    try:
        with TestClient(app) as client:
            response = client.get("/api/videos")
            assert response.status_code == 200
            assert video_id not in {video["id"] for video in response.json()}
            assert client.get("/api/analyses/active").json() is None
            assert client.post(f"/api/analyses/{analysis_id}/cancel").status_code == 404
            assert client.get(content_path).status_code == 404
            assert client.get(capacity_path).status_code == 404
            assert client.put(capacity_path, json=capacity).status_code == 404
            assert client.get(rule_path).status_code == 404
            assert client.put(rule_path, json=settings).status_code == 404
            history = client.get("/api/analyses")
            assert history.status_code == 200
            assert not {analysis_id, second_analysis_id}.intersection(
                item["id"] for item in history.json()["items"]
            )
            for url in paths:
                assert client.get(url).status_code == 404, url
            assert client.post(paths[2], json={"name": "zone", "points": points}).status_code == 404
            assert client.post("/api/analyses", json={"video_id": video_id, "zone_id": zone_id}).status_code == 404

            user["role"] = "event_reviewer"
            assert client.put(review_path, json=decision).status_code == 404

            user["organization_id"] = org_id
            assert client.get(content_path).status_code == 403
            assert client.put(capacity_path, json=capacity).status_code == 403
            assert client.put(rule_path, json=settings).status_code == 403
            user["role"] = "business_admin"
            assert client.put(rule_path, json=settings).json() == settings
            video = client.get(content_path, headers={"Range": "bytes=0-31"})
            assert video.status_code == 206
            assert video.headers["content-type"] == "video/mp4"
            assert video.headers["content-range"] == f"bytes 0-31/{len(mp4_bytes)}"
            assert video.headers["cache-control"] == "private, no-store"
            assert video.content == mp4_bytes[:32]
            user["role"] = "event_reviewer"
            assert {video["id"] for video in client.get("/api/videos").json()} == {video_id}
            first_page = client.get("/api/analyses?limit=1").json()
            assert first_page["next_before_id"] == second_analysis_id
            assert first_page["items"][0]["zone_name"] is None
            assert first_page["items"][0]["status"] == "failed"
            second_page = client.get(f"/api/analyses?limit=1&before_id={second_analysis_id}").json()
            assert second_page["next_before_id"] is None
            assert [(item["id"], item["video_name"], item["zone_name"]) for item in second_page["items"]] == [
                (analysis_id, "other.mp4", "Other zone")
            ]
            for url in paths:
                assert client.get(url).status_code == 200, url
            response = client.put(review_path, json=decision)
            assert response.status_code == 200
            assert response.json()["review_status"] == "confirmed"

            user["role"] = "viewer"
            assert client.get("/api/analyses/active").status_code == 403
            assert client.post(f"/api/analyses/{analysis_id}/cancel").status_code == 403
            assert client.get(paths[4]).status_code == 200
            assert client.get("/api/analyses").status_code == 200
            assert client.put(review_path, json=decision).status_code == 403
            assert client.post("/api/analyses", json={"video_id": video_id, "zone_id": zone_id}).status_code == 403

            user.update(role="platform_admin", organization_id=None)
            assert client.get("/api/videos").status_code == 403
            assert client.get("/api/analyses").status_code == 403
    finally:
        app.dependency_overrides.pop(require_user, None)
        with get_connection() as conn:
            conn.execute("DELETE FROM videos WHERE organization_id = %s", (org_id,))
            conn.execute("DELETE FROM organizations WHERE id = %s", (org_id,))
