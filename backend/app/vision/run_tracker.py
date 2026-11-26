import sys
import os
import json
import time

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from app.vision.person_tracker import PersonTracker


def run_test(video_path: str):
    tracker = PersonTracker()
    analysis_id = "test_analysis_001"
    
    print(f"--- Video Analizi Başlıyor: {video_path} ---")
    start_time = time.time()
    
    try:
        # Tüm videoyu işleyip kare listesini alıyoruz
        results = tracker.analyze_video(video_path=video_path, analysis_id=analysis_id)
    except FileNotFoundError as e:
        print(e)
        return

    elapsed = time.time() - start_time
    total_frames = len(results)
    fps = total_frames / elapsed if elapsed > 0 else 0

    print(f"Toplam İşlenen Kare: {total_frames} | Ortalama Hız: {fps:.2f} FPS")
    
    # Ekibe (Zeynep ve Fuat) paylaşılacak ilk dolu karenin sözleşme uyumlu JSON çıktısı
    for frame_detections in results:
        if len(frame_detections) > 0:
            print("\n--- ÖRNEK TEK KARE ÇIKTISI (contracts.md Uyumlu) ---")
            print(json.dumps(frame_detections, indent=2))
            break


if __name__ == "__main__":
    run_test("test_video.mp4")