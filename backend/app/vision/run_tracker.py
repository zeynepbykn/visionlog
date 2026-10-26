"""
=============================================================================
VISIONLOG PROJESİ — 4. GÜN MODÜL TEST VE BARET EŞLEŞTİRME BETİĞİ
=============================================================================
Sorumlu: Kişi 2
=============================================================================
"""

import sys
import os

# [2. GÜN GÖREVİ]: Path (Modül Yolu) Ayarı
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import cv2
from app.vision.person_tracker import PersonTracker


def run_test(video_path: str):
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print(f"Hata: Video dosyası açılamadı veya bulunamadı -> {video_path}")
        return

    fps = cap.get(cv2.CAP_PROP_FPS)
    tracker = PersonTracker()
    frame_count = 0

    # [4. GÜN TESTİ]: Beyza'dan (Kişi 1) gelebilecek örnek normalize baret kutuları [sol, üst, sağ, alt]
    mock_helmet_detections = [
        [0.2600, 0.1300, 0.3100, 0.2000]  # Örnek kafa üstü baret kutusu
    ]

    print("--- 4. GÜN: KİŞİ TAKİP VE BARET EŞLEŞTİRME TESTİ BAŞLADI ---")
    
    while cap.isOpened():
        ret, frame = cap.read()
        
        if not ret or frame_count > 30:
            break

        # [4. GÜN GÖREVİ]: Baret listesi ile birlikte modülü çağırıyoruz
        detections, current_frame = tracker.process_video_frame(
            frame, 
            frame_count, 
            fps, 
            helmet_detections=mock_helmet_detections
        )
        
        for det in detections:
            print(f"4. Gün Çıktısı (Baret Durumu Dahil): {det}")

        frame_count += 1

    cap.release()
    print("--- 4. GÜN TESTİ BAŞARIYLA TAMAMLANDI ---")


if __name__ == "__main__":
    run_test("test_video.mp4")