"""Doğrulanan olaylara bağlanan İSG iyileştirme kaydı testleri."""

from fastapi.testclient import TestClient

from app.auth import require_user
from app.db.database import get_connection
from app.main import app


def test_improvement_requires_confirmed_event_reviewer_role_and_org_isolation():
    with get_connection() as conn:
        org_a = conn.execute("INSERT INTO organizations (name) VALUES ('ISG Org A') RETURNING id").fetchone()[0]
        org_b = conn.execute("INSERT INTO organizations (name) VALUES ('ISG Org B') RETURNING id").fetchone()[0]
        video_id = conn.execute(
            "INSERT INTO videos (organization_id, filename, file_path) VALUES (%s, 'a.mp4', 'a.mp4') RETURNING id",
            (org_a,),
        ).fetchone()[0]
        analysis_id = conn.execute(
            "INSERT INTO analyses (video_id, status) VALUES (%s, 'completed') RETURNING id",
            (video_id,),
        ).fetchone()[0]
        confirmed_id = conn.execute(
            """INSERT INTO events (organization_id, analysis_id, video_id, event_type, started_at_s, review_status)
               VALUES (%s, %s, %s, 'restricted_entry', 1.0, 'confirmed') RETURNING id""",
            (org_a, analysis_id, video_id),
        ).fetchone()[0]
        pending_id = conn.execute(
            """INSERT INTO events (organization_id, analysis_id, video_id, event_type, started_at_s)
               VALUES (%s, %s, %s, 'restricted_entry', 2.0) RETURNING id""",
            (org_a, analysis_id, video_id),
        ).fetchone()[0]
        conn.commit()

    user = {"id": None, "role": "event_reviewer", "organization_id": org_a}
    app.dependency_overrides[require_user] = lambda: user
    try:
        with TestClient(app) as client:
            assert client.get(f"/api/events/{confirmed_id}/improvement").json() is None

            rejected = client.put(
                f"/api/events/{pending_id}/improvement",
                json={"finding": "Yaya yolu dar", "action_taken": "Palet taşındı"},
            )
            assert rejected.status_code == 422

            empty_text = client.put(
                f"/api/events/{confirmed_id}/improvement",
                json={"finding": "   ", "action_taken": "Önlem"},
            )
            assert empty_text.status_code == 422

            created = client.put(
                f"/api/events/{confirmed_id}/improvement",
                json={
                    "finding": "Yaya yolu paletlerle daralmış.",
                    "action_taken": "Paletler makine çevresinden taşındı.",
                    "implemented_on": "2026-12-28",
                },
            )
            assert created.status_code == 200
            data = created.json()
            assert data["event_id"] == confirmed_id
            assert data["implemented_on"] == "2026-12-28"

            fetched = client.get(f"/api/events/{confirmed_id}/improvement")
            assert fetched.status_code == 200
            assert fetched.json()["finding"] == "Yaya yolu paletlerle daralmış."

            user["role"] = "viewer"
            assert client.get(f"/api/events/{confirmed_id}/improvement").status_code == 200
            assert client.put(
                f"/api/events/{confirmed_id}/improvement",
                json={"finding": "Değişiklik", "action_taken": "Yetkisiz"},
            ).status_code == 403

            user["role"] = "event_reviewer"
            user["organization_id"] = org_b
            assert client.get(f"/api/events/{confirmed_id}/improvement").status_code == 404
            assert client.put(
                f"/api/events/{confirmed_id}/improvement",
                json={"finding": "Başka işletme", "action_taken": "Yetkisiz"},
            ).status_code == 404
    finally:
        app.dependency_overrides.pop(require_user, None)
        with get_connection() as conn:
            conn.execute("DELETE FROM videos WHERE id = %s", (video_id,))
            conn.execute("DELETE FROM organizations WHERE id = ANY(%s)", ([org_a, org_b],))
            conn.commit()
