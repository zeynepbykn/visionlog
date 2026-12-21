from io import BytesIO

import pytest
from fastapi import HTTPException, UploadFile

from app.api import videos


@pytest.mark.parametrize("name,content,status", [
    ("video.avi", b"test", 400),
    ("empty.mp4", b"", 400),
    ("fake.mp4", b"not an mp4", 400),
    ("broken.mp4", b"\x00\x00\x00\x14ftypisom", 400),
    ("large.mp4", b"x" * 33, 413),
])
def test_invalid_upload_leaves_no_file(monkeypatch, tmp_path, name, content, status):
    monkeypatch.setattr(videos, "VIDEOS_DIR", tmp_path)
    monkeypatch.setattr(videos, "MAX_VIDEO_BYTES", 32)
    with pytest.raises(HTTPException) as error:
        videos.upload_video(UploadFile(BytesIO(content), filename=name), {"organization_id": 1})
    assert error.value.status_code == status
    assert not list(tmp_path.iterdir())


def test_database_failure_removes_upload(monkeypatch, tmp_path, mp4_bytes):
    def unavailable():
        raise RuntimeError("offline")

    folder = tmp_path / "uploads"
    monkeypatch.setattr(videos, "VIDEOS_DIR", folder)
    monkeypatch.setattr(videos, "get_connection", unavailable)
    with pytest.raises(RuntimeError, match="offline"):
        videos.upload_video(UploadFile(BytesIO(mp4_bytes), filename="sample.MP4"), {"organization_id": 1})
    assert not list(folder.iterdir())
