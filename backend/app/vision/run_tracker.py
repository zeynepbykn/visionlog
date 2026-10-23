import sys
import os

# Projenin 'backend' klasörünü Python arama yoluna ekliyoruz
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from app.vision.person_tracker import PersonTracker

import cv2
from app.vision.person_tracker import PersonTracker

def run_test(video_path: str):
    """
    Test Çalıştırıcı:
    Verilen yoldaki video dosyasını OpenCV ile açar, ilk 30 karesini işler 
    ve elde edilen tespit verilerini terminale yazdırır.
    """
    # Videoyu açıyoruz
    cap = cv2.VideoCapture(video_path)
    
    # Video dosyasının doğru şekilde açılıp açılmadığını kontrol ediyoruz
    if not cap.isOpened():
        print(f"Hata: Video dosyası açılamadı veya bulunamadı -> {video_path}")
        return

    # Videonun FPS (saniyedeki kare sayısı) bilgisini okuyoruz
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    # Kişi takip modülümüzü başlatıyoruz
    tracker = PersonTracker()
    frame_count = 0

    print("--- Video İşleme Başladı ---")
    
    while cap.isOpened():
        # Kare kare okuma yapıyoruz (ret: kare okundu mu?, frame: kare görüntüsü)
        ret, frame = cap.read()
        
        # Video bittiyse veya ilk 30 kare işlendiyse testi sonlandırıyoruz
        if not ret or frame_count > 30:
            break

        # Mevcut kareyi PersonTracker modülümüzden geçiriyoruz
        detections = tracker.process_video_frame(frame, frame_count, fps)
        
        # Her tespit edilen kişi verisini terminal ekranına yazdırıyoruz
        for det in detections:
            print(det)

        frame_count += 1

    # Video kaynağını serbest bırakıyoruz
    cap.release()
    print("--- Video İşleme Bitti ---")

if __name__ == "__main__":
    # Test etmek istediğiniz örnek MP4 videosunun yolunu buraya yazabilirsiniz
    run_test("test_video.mp4") 