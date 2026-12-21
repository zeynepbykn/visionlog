"""Temel video, bölge, analiz ve sözleşme güvenlik akışı testleri."""

from pathlib import Path
from fastapi.testclient import TestClient
import pytest

from app.auth import require_user
from app.db.database import get_connection
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def existing_api_contract_user():
    # Bu eski sözleşme testleri API davranışını doğrular; giriş ayrı test edilir.
    app.dependency_overrides[require_user] = lambda: {"id": 1, "role": "business_admin", "organization_id": 1}
    yield
    app.dependency_overrides.pop(require_user, None)


def test_video_zone_analysis_contract_flow(mp4_bytes):
    # 1. Video yükleme ve yanıtta fiziksel dosya yolu gizliliği
    res_video = client.post(
        "/api/videos",
        files={"file": ("test_clip.mp4", mp4_bytes, "video/mp4")},
    )
    assert res_video.status_code == 201
    video_data = res_video.json()
    video_id = video_data["id"]
    assert "file_path" not in video_data
    assert "preview_path" not in video_data

    saved_disk_path = None
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT file_path FROM videos WHERE id = %s", (video_id,))
                row = cur.fetchone()
                if row:
                    saved_disk_path = Path(row[0])

        # 2. Yasaklı bölge ekleme
        res_zone = client.post(
            f"/api/videos/{video_id}/zones",
            json={
                "name": "Test Yasak Bölge",
                "points": [[0.1, 0.1], [0.6, 0.1], [0.6, 0.6], [0.1, 0.6]],
            },
        )
        assert res_zone.status_code == 201

        payload = {"video_id": video_id, "zone_id": res_zone.json()["id"]}
        assert client.post("/api/analyses", json={"video_id": video_id}).status_code == 422
        assert client.post("/api/analyses", json={**payload, "zone_id": -1}).status_code == 422

        # 3. İlk analiz başlatma -> 201 queued
        res_analysis_1 = client.post("/api/analyses", json=payload)
        assert res_analysis_1.status_code == 201
        analysis_data = res_analysis_1.json()
        analysis_id = analysis_data["id"]
        assert analysis_data["status"] == "queued"

        # 4. Aktif analiz varken ikinci analiz -> 409 Conflict
        res_analysis_2 = client.post("/api/analyses", json=payload)
        assert res_analysis_2.status_code == 409

        # 5. Olay listeleme -> 200 OK
        res_events = client.get(f"/api/analyses/{analysis_id}/events")
        assert res_events.status_code == 200
        assert res_events.json() == []
    finally:
        # Test verilerini ve geçici dosyayı temizle
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM videos WHERE id = %s", (video_id,))
            conn.commit()
        if saved_disk_path and saved_disk_path.exists():
            saved_disk_path.unlink()
