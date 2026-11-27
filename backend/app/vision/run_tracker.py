"""
=============================================================================
VISIONLOG PROJESİ — TAKİP MODÜLÜ BAĞIMSIZ TEST VE PERFORMANS BETİĞİ
=============================================================================
Sorumlu       : Kübra (Kişi 2)
Görevi        : PersonTracker sınıfını API veya arayüze ihtiyaç duymadan
                izinli örnek MP4 üzerinde çalıştırmak, işleme hızını (FPS)
                ölçmek ve contracts.md uyumlu örnek kare çıktısını doğrulamaktır.
=============================================================================
"""

import sys
import os
import json
import time

# Terminalden farklı dizinlerde çalıştırıldığında 'app' paketinin bulunmasını sağlar
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from app.vision.person_tracker import PersonTracker


def run_test(video_path: str):
    """
    Verilen örnek MP4 videosu üzerinde tüm kareleri analiz eder,
    ortalama FPS performansını hesaplar ve ilk dolu karenin JSON çıktısını basar.
    """
    tracker = PersonTracker()
    analysis_id = 12

    print(f"--- Video Analizi Başlıyor: {video_path} ---")
    start_time = time.time()

    try:
        # Tüm videoyu uçtan uca işle ve kare zarfı listesini al
        results = tracker.analyze_video(video_path=video_path, analysis_id=analysis_id)
    except FileNotFoundError as e:
        print(f"Hata: {e}")
        return

    # Toplam geçen süre ve ortalama kare hızı (FPS) hesabı
    elapsed = time.time() - start_time
    total_frames = len(results)
    fps = total_frames / elapsed if elapsed > 0 else 0.0

    print(f"Toplam İşlenen Kare : {total_frames}")
    print(f"Toplam Süre         : {elapsed:.2f} sn")
    print(f"Ortalama Hız        : {fps:.2f} FPS")

    # İnsan tespiti bulunan ilk karenin sözleşme uyumlu JSON zarfını ekrana yazdır
    for frame_data in results:
        if len(frame_data["tracks"]) > 0:
            print("\n--- ÖRNEK TEK KARE ÇIKTISI (contracts.md Uyumlu) ---")
            print(json.dumps(frame_data, indent=2))
            break


if __name__ == "__main__":
    run_test("test_video.mp4")