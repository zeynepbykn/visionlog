from fastapi.testclient import TestClient

from app.auth import require_user
from app.db.database import get_connection
from app.main import app


def test_overview_counts_and_lists_only_the_managers_organization():
    with get_connection() as conn:
        org_ids = []
        video_ids = []
        analysis_ids = []
        for name in ("Overview A", "Overview B"):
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

        for index in range(9):
            conn.execute(
                """INSERT INTO events (organization_id, analysis_id, video_id, event_type,
                   started_at_s, review_status) VALUES (%s, %s, %s, 'restricted_entry', %s, %s)""",
                (org_ids[0], analysis_ids[0], video_ids[0], index, "confirmed" if index == 8 else None),
            )
        conn.execute(
            """INSERT INTO events (organization_id, analysis_id, video_id, event_type, started_at_s)
               VALUES (%s, %s, %s, 'capacity_exceeded', 0)""",
            (org_ids[1], analysis_ids[1], video_ids[1]),
        )

    user = {"id": 1, "role": "business_admin", "organization_id": org_ids[0]}
    app.dependency_overrides[require_user] = lambda: user
    try:
        with TestClient(app) as client:
            response = client.get("/api/overview")
            assert response.status_code == 200
            data = response.json()
            assert data["organization_name"] == "Overview A"
            assert data["pending_count"] == 8
            assert [event["started_at_s"] for event in data["pending_events"]] == [7, 6, 5, 4, 3, 2]
            assert all(event["analysis_id"] == analysis_ids[0] for event in data["pending_events"])
            assert [item["id"] for item in data["recent_analyses"]] == [analysis_ids[0]]
            assert client.get(f"/api/analyses/{analysis_ids[0]}").json()["video_name"] == "Overview A.mp4"
            assert client.get(f"/api/analyses/{analysis_ids[1]}").status_code == 404

            user["organization_id"] = org_ids[1]
            data = client.get("/api/overview").json()
            assert data["pending_count"] == 1
            assert data["pending_events"][0]["event_type"] == "capacity_exceeded"
            assert [item["id"] for item in data["recent_analyses"]] == [analysis_ids[1]]

            user["role"] = "event_reviewer"
            assert client.get("/api/overview").status_code == 403
    finally:
        app.dependency_overrides.pop(require_user, None)
        with get_connection() as conn:
            conn.execute("DELETE FROM videos WHERE id = ANY(%s)", (video_ids,))
            conn.execute("DELETE FROM organizations WHERE id = ANY(%s)", (org_ids,))
