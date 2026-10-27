"""
=============================================================================
VISIONLOG PROJESİ — 5. GÜN: PERFORMANS, FPS ÖLÇÜMÜ VE GENEL TEST BETİĞİ
=============================================================================
Sorumlu: Kişi 2 (Video, Tespit, Takip ve Kişi-Baret Eşleştirme)
Görevi: Modelin saniyede kaç kare işlediğini (FPS) ve kare başına düşen 
        işleme süresini (ms) ölçerek sistem performansını doğrulamaktır.
=============================================================================
"""

import sys
import os
import time

# [2. GÜN GÖREVİ]: Path (Modül Yolu) Ayarı
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import cv2
from app.vision.person_tracker import PersonTracker


def run_test(video_path: str):
    """
    [5. GÜN GÖREVİ]: Video takibi yaparken işlem hızını (FPS ve ms) ölçer.
    """
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print(f"Hata: Video dosyası açılamadı veya bulunamadı -> {video_path}")
        return

    video_fps = cap.get(cv2.CAP_PROP_FPS)
    tracker = PersonTracker()
    frame_count = 0
    total_processing_time = 0.0

    # Örnek normalize baret kutuları [sol, üst, sağ, alt]
    mock_helmet_detections = [
        [0.2600, 0.1300, 0.3100, 0.2000]
    ]

    print("--- 5. GÜN: PERFORMANS VE FPS ÖLÇÜM TESTİ BAŞLADI ---")
    
    while cap.isOpened():
        ret, frame = cap.read()
        
        # Test için ilk 30 kareyi işleyip duruyoruz
        if not ret or frame_count > 30:
            break

        # -------------------------------------------------------------------
        # [5. GÜN GÖREVİ]: İşleme Süresi Ölçümü Başlangıcı
        # -------------------------------------------------------------------
        start_time = time.time()

        detections, current_frame = tracker.process_video_frame(
            frame, 
            frame_count, 
            video_fps, 
            helmet_detections=mock_helmet_detections
        )

        # Karenin işlenme süresi (saniye cinsinden)
        elapsed_time = time.time() - start_time
        total_processing_time += elapsed_time

        # Milisaniye ve anlık FPS hesabı
        frame_ms = elapsed_time * 1000
        current_fps = 1.0 / elapsed_time if elapsed_time > 0 else 0.0

        for det in detections:
            print(f"Kare #{frame_count} | Tespit: {det} | Süre: {frame_ms:.2f} ms | Anlık FPS: {current_fps:.2f}")

        frame_count += 1

    cap.release()

    # -----------------------------------------------------------------------
    # [5. GÜN GÖREVİ]: Ortalama Performans Raporu
    # -----------------------------------------------------------------------
    if frame_count > 0 and total_processing_time > 0:
        avg_fps = frame_count / total_processing_time
        avg_ms = (total_processing_time / frame_count) * 1000
        print("\n================ PERFORMANS RAPORU ================")
        print(f"Toplam İşlenen Kare : {frame_count}")
        print(f"Ortalama İşleme Hızı : {avg_fps:.2f} FPS")
        print(f"Kare Başına Süre     : {avg_ms:.2f} ms")
        print("==================================================")

    print("--- 5. GÜN TESTİ BAŞARIYLA TAMAMLANDI ---")


if __name__ == "__main__":
    run_test("test_video.mp4")