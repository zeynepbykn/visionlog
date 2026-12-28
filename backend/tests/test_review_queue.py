"""Bekleyen olaylar ve inceleme kuyruğu API testleri."""

from fastapi.testclient import TestClient

from app.auth import require_user
from app.db.database import get_connection
from app.main import app


def test_review_queue_filters_paginates_and_isolates_organizations():
    with get_connection() as conn:
        org_ids = []
        video_ids = []
        analysis_ids = []
        for name in ("Queue Org A", "Queue Org B"):
            org_id = conn.execute(
                "INSERT INTO organizations (name) VALUES (%s) RETURNING id", (name,)
            ).fetchone()[0]
            video_id = conn.execute(
                """INSERT INTO videos (organization_id, filename, file_path)
                   VALUES (%s, %s, 'test.mp4') RETURNING id""",
                (org_id, name + ".mp4"),
            ).fetchone()[0]
            analysis_id = conn.execute(
                "INSERT INTO analyses (video_id, status) VALUES (%s, 'completed') RETURNING id",
                (video_id,),
            ).fetchone()[0]
            org_ids.append(org_id)
            video_ids.append(video_id)
            analysis_ids.append(analysis_id)

        org_a_event_ids = []
        for index, review_status in enumerate([None, None, None, "confirmed", "false_positive"]):
            event_id = conn.execute(
                """INSERT INTO events (organization_id, analysis_id, video_id, event_type,
                   started_at_s, evidence_timestamp_s, review_status)
                   VALUES (%s, %s, %s, 'restricted_entry', %s, %s, %s) RETURNING id""",
                (org_ids[0], analysis_ids[0], video_ids[0], float(index), float(index), review_status),
            ).fetchone()[0]
            org_a_event_ids.append(event_id)

        conn.execute(
            """INSERT INTO events (organization_id, analysis_id, video_id, event_type, started_at_s)
               VALUES (%s, %s, %s, 'capacity_exceeded', 0.0)""",
            (org_ids[1], analysis_ids[1], video_ids[1]),
        )
        conn.commit()

    user = {"id": 1, "role": "event_reviewer", "organization_id": org_ids[0]}
    app.dependency_overrides[require_user] = lambda: user
    try:
        with TestClient(app) as client:
            first_page = client.get("/api/events", params={"limit": 2})
            assert first_page.status_code == 200
            data = first_page.json()
            assert data["pending_count"] == 3
            assert [item["id"] for item in data["items"]] == [org_a_event_ids[2], org_a_event_ids[1]]
            assert data["items"][0]["video_name"] == "Queue Org A.mp4"
            assert data["items"][0]["analysis_status"] == "completed"
            assert data["next_before_id"] == org_a_event_ids[1]

            second_page = client.get("/api/events", params={"before_id": data["next_before_id"], "limit": 2})
            assert second_page.status_code == 200
            assert [item["id"] for item in second_page.json()["items"]] == [org_a_event_ids[0]]
            assert second_page.json()["next_before_id"] is None

            confirmed = client.get("/api/events", params={"status": "confirmed"}).json()
            assert confirmed["pending_count"] == 3
            assert [item["id"] for item in confirmed["items"]] == [org_a_event_ids[3]]

            false_alarm = client.get("/api/events", params={"status": "false_positive"}).json()
            assert [item["id"] for item in false_alarm["items"]] == [org_a_event_ids[4]]

            all_events = client.get("/api/events", params={"status": "all"}).json()
            assert len(all_events["items"]) == 5

            review_res = client.put(
                f"/api/events/{org_a_event_ids[2]}/review",
                json={"decision": "confirmed", "note": "Kuyruktan onaylandı"},
            )
            assert review_res.status_code == 200
            after_review = client.get("/api/events").json()
            assert after_review["pending_count"] == 2
            assert org_a_event_ids[2] not in [item["id"] for item in after_review["items"]]

            user["role"] = "viewer"
            assert client.get("/api/events").status_code == 200

            user["role"] = "platform_admin"
            user["organization_id"] = None
            assert client.get("/api/events").status_code == 403
    finally:
        app.dependency_overrides.pop(require_user, None)
        with get_connection() as conn:
            conn.execute("DELETE FROM videos WHERE id = ANY(%s)", (video_ids,))
            conn.execute("DELETE FROM organizations WHERE id = ANY(%s)", (org_ids,))
            conn.commit()
