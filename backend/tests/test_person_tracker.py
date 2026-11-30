"""
=============================================================================
VISIONLOG PROJESİ — TAKİP MODÜLÜ SÖZLEŞME DOĞRULAMA TESTLERİ
=============================================================================
Sorumlu : Kübra (Kişi 2)
Amaç    : PersonTracker çıktılarının docs/contracts.md veri sözleşmesine
          (anahtar isimleri, normalize koordinatlar, track_id=None ve
          helmet_status='unknown') %100 uyduğunu doğrulamaktır.
=============================================================================
"""

import numpy as np
import torch
from unittest.mock import MagicMock, patch
from app.vision.person_tracker import PersonTracker


def _create_mock_box(xyxy_pixels, track_id=None):
    """Testler için sahte YOLO tespit kutusu üretir."""
    box = MagicMock()
    box.xyxy = [torch.tensor(xyxy_pixels, dtype=torch.float32)]
    box.id = [torch.tensor(track_id)] if track_id is not None else None
    return box


@patch("app.vision.person_tracker.YOLO")
def test_empty_frame_returns_valid_envelope(mock_yolo_cls):
    """Boş (None) kare geldiğinde çökmeden standart boş zarf dönmelidir."""
    tracker = PersonTracker(model_path="dummy.pt")
    payload, raw_frame = tracker.process_video_frame(
        frame=None, frame_index=0, fps=25.0, analysis_id=12
    )

    assert raw_frame is None
    assert payload == {
        "analysis_id": 12,
        "frame_index": 0,
        "timestamp_s": 0.0,
        "tracks": []
    }


@patch("app.vision.person_tracker.YOLO")
def test_contracts_schema_and_normalization(mock_yolo_cls):
    """
    Tespit edilen kişilerin contracts.md şemasına uygun döndüğünü,
    koordinatların [0, 1] aralığına normalize edildiğini ve
    kararsız takip kimliğinin None (JSON: null) olarak atandığını doğrular.
    """
    mock_model = MagicMock()
    mock_yolo_cls.return_value = mock_model

    # 1000x500 çözünürlüklü sahte bir görüntü karesi (yükseklik=500, genişlik=1000)
    fake_frame = np.zeros((500, 1000, 3), dtype=np.uint8)

    # 1. kişi: Kararlı ID=4 | 2. kişi: Kararsız ID=None (sözleşme gereği -1 değil None olmalı)
    box1 = _create_mock_box([200.0, 50.0, 400.0, 400.0], track_id=4)
    box2 = _create_mock_box([500.0, 100.0, 750.0, 450.0], track_id=None)

    mock_result = MagicMock()
    mock_result.boxes = [box1, box2]
    mock_model.track.return_value = [mock_result]

    tracker = PersonTracker(model_path="dummy.pt")
    payload, returned_frame = tracker.process_video_frame(
        frame=fake_frame, frame_index=125, fps=25.0, analysis_id=12
    )

    # Kare zarfı üst alanlarının kontrolü
    assert returned_frame is fake_frame
    assert payload["analysis_id"] == 12
    assert payload["frame_index"] == 125
    assert payload["timestamp_s"] == 5.0
    assert len(payload["tracks"]) == 2

    # 1. kişi kontrolü: [200/1000, 50/500, 400/1000, 400/500] -> [0.2, 0.1, 0.4, 0.8]
    t1 = payload["tracks"][0]
    assert set(t1.keys()) == {"track_id", "bbox_xyxy", "helmet_status"}
    assert t1["track_id"] == 4
    assert t1["bbox_xyxy"] == [0.2, 0.1, 0.4, 0.8]
    assert t1["helmet_status"] == "unknown"

    # 2. kişi kontrolü: Kimlik yoksa None dönmeli
    t2 = payload["tracks"][1]
    assert t2["track_id"] is None
    assert t2["bbox_xyxy"] == [0.5, 0.2, 0.75, 0.9]
    assert t2["helmet_status"] == "unknown"

    # ByteTrack algoritmasının açıkça çağrıldığının doğrulanması
    mock_model.track.assert_called_once()
    _, kwargs = mock_model.track.call_args
    assert kwargs["tracker"] == "bytetrack.yaml"
    assert kwargs["classes"] == [0]