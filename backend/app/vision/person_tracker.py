from typing import List, Dict, Any
import cv2
from ultralytics import YOLO

class PersonTracker:
    """
    Kişi Tespiti ve Takip Modülü (Person Tracker)
    ---------------------------------------------
    Görevi: Videodaki her kareyi işleyerek insanları tespit etmek, ByteTrack ile 
    takip numarası (track_id) atamak ve tespit edilen koordinatları 
    sözleşmeye (contracts.md) uygun normalize formatta üretmektir.
    """
    
    def __init__(self, model_path: str = "yolov8n.pt"):
        """
        Model Başlatıcı:
        YOLOv8 hafif nesne tespit modelini (yolov8n) yükler.
        İlk çalıştırmada ağırlık dosyası yoksa Ultralytics otomatik olarak indirir.
        """
        self.model = YOLO(model_path)

    def process_video_frame(self, frame, frame_number: int, fps: float) -> List[Dict[str, Any]]:
        """
        Tek bir video karesini analiz eder ve tespit edilen kişileri döner.

        Parametreler:
        - frame: OpenCV ile okunan ham video kresi (numpy array)
        - frame_number: İşlenen karenin sıra numarası (0, 1, 2...)
        - fps: Videonun saniye başına kare sayısı (Frame Per Second)

        Dönüş Değeri:
        - List[Dict]: Her tespit edilen kişi için normalize edilmiş bilgi sözlüğü listesi
        """
        # Karenin piksel cinsinden yükseklik ve genişlik değerlerini alıyoruz
        height, width, _ = frame.shape
        
        # Gerçek zaman hesabını yapıyoruz: Videodaki saniye bilgisi = kare numarası / fps
        # (Örn: 30. kare / 30 FPS = 1.0. saniye)
        timestamp_seconds = frame_number / fps if fps > 0 else 0.0
        
        # YOLOv8 Takip İşlemi:
        # - persist=True: Kareler arasında nesne kimliklerini (ID) korur.
        # - classes=[0]: COCO veri setinde 0. sınıf "person" (insan/kişi) sınıfıdır. Sadece insanları arar.
        # - verbose=False: Terminale her kare için gereksiz log basılmasını engeller.
        results = self.model.track(frame, persist=True, classes=[0], verbose=False)
        
        detections = []
        
        # Eğer karede herhangi bir nesne tespit edildiyse
        if results and len(results) > 0 and results[0].boxes is not None:
            boxes = results[0].boxes
            
            for box in boxes:
                # Bounding Box Koordinatları: [x_min, y_min, x_max, y_max] piksel cinsinden
                xyxy = box.xyxy[0].tolist()
                
                # Takip Numarası (Track ID):
                # ByteTrack henüz nesneye kararlı bir ID atayamadıysa varsayılan olarak -1 döner.
                track_id = int(box.id[0]) if box.id is not None else -1
                
                # KOORDİNAT NORMALİZASYONU (0 - 1 Aralığına Dönüştürme):
                # Ekrandaki genişlik ve yüksekliğe bölerek piksel bağımsız hale getiriyoruz.
                # Format: [sol, üst, sağ, alt] -> [x_min/w, y_min/h, x_max/w, y_max/h]
                normalized_bbox = [
                    round(xyxy[0] / width, 4),   # sol (x_min)
                    round(xyxy[1] / height, 4),  # üst (y_min)
                    round(xyxy[2] / width, 4),   # sağ (x_max)
                    round(xyxy[3] / height, 4)   # alt (y_max)
                ]
                
                # Ekip ortak kararına (contracts.md) uygun veri yapısını oluşturuyoruz
                detections.append({
                    "frame_number": frame_number,
                    "timestamp_seconds": round(timestamp_seconds, 2),
                    "track_id": track_id,
                    "bbox": normalized_bbox
                })
                
        return detections