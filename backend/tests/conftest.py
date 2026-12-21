import pytest


@pytest.fixture
def mp4_bytes(tmp_path):
    import cv2
    import numpy as np

    path = tmp_path / "sample.mp4"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 10, (64, 64))
    try:
        assert writer.isOpened()
        writer.write(np.zeros((64, 64, 3), dtype=np.uint8))
    finally:
        writer.release()
    return path.read_bytes()
