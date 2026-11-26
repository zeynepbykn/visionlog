"""
=============================================================================
VISIONLOG PROJESİ — KİŞİ TESPİT VE BYTETRACK TAKİP MODÜLÜ
=============================================================================
Sorumlu: Kübra (Kişi 2)
Uyumluluk: docs/contracts.md veri sözleşmesine %100 uyumludur.
=============================================================================
"""

from typing import List, Dict, Any, Tuple, Callable, Optional
import cv2
from ultralytics import YOLO


class PersonTracker:
    """
    Videodaki kişileri YOLOv8 ile tespit eden, ByteTrack ile takip eden ve
    contracts.md sözleşmesine uygun normalize veri üreten sınıf.
    """
    
    def __init__(self, model_path: str = "yolov8n.pt"):
        self.model = YOLO(model_path)

    def process_video_frame(
        self, 
        frame, 
        frame_index: int, 
        fps: float, 
        analysis_id: str = "default_analysis"
    ) -> Tuple[List[Dict[str, Any]], Any]:
        """
        Tek bir video karesini analiz eder ve sözleşmeye uygun tespit listesi döner.
        
        Dönüş Yapısı (contracts.md):
        - detections: [
            {
                "analysis_id": str,
                "frame_index": int,
                "timestamp_s": float,
                "track_id": int,
                "bbox_xyxy": [x_min, y_min, x_max, y_max] # [0, 1] aralığında
            }
          ]
        - frame: Kanıt görüntüsü kaydı için ham video karesi
        """
        if frame is None:
            return [], None

        height, width, _ = frame.shape
        timestamp_s = frame_index / fps if fps > 0 else 0.0
        
        # ByteTrack takip algoritması açıkça belirtildi
        results = self.model.track(
            frame, 
            persist=True, 
            classes=[0], 
            tracker="bytetrack.yaml", 
            verbose=False
        )
        
        detections = []
        
        if results and len(results) > 0 and results[0].boxes is not None:
            boxes = results[0].boxes
            
            for box in boxes:
                # Kararsız takip kimliği (track_id = -1) filtresi:
                # ByteTrack henüz kararlı ID atamadıysa olay motorunu yanıltmamak için atlanır.
                if box.id is None:
                    continue
                
                track_id = int(box.id[0])
                xyxy = box.xyxy[0].tolist()
                
                # [0, 1] aralığına normalize edilmiş koordinatlar
                normalized_bbox = [
                    round(max(0.0, min(1.0, xyxy[0] / width)), 4),
                    round(max(0.0, min(1.0, xyxy[1] / height)), 4),
                    round(max(0.0, min(1.0, xyxy[2] / width)), 4),
                    round(max(0.0, min(1.0, xyxy[3] / height)), 4)
                ]
                
                detections.append({
                    "analysis_id": analysis_id,
                    "frame_index": frame_index,
                    "timestamp_s": round(timestamp_s, 2),
                    "track_id": track_id,
                    "bbox_xyxy": normalized_bbox
                })
                
        return detections, frame

    def analyze_video(
        self, 
        video_path: str, 
        analysis_id: str,
        on_frame_processed: Optional[Callable[[List[Dict[str, Any]], Any], None]] = None
    ) -> List[List[Dict[str, Any]]]:
        """
        [26 Kasım Görevi]: Sude'nin API / worker akışının doğrudan çağırabileceği 
        uçtan uca video okuma ve takip fonksiyonu.
        
        Parametreler:
        - video_path: MP4 dosyasının yerel yolu
        - analysis_id: Başlatılan analizin benzersiz kimliği
        - on_frame_processed: Her kare işlendiğinde Zeynep (geometri) ve Fuat (olay motoru)
                              zincirini tetiklemek için opsiyonel callback fonksiyonu.
                              
        Dönüş: Tüm videonun kare bazlı tespit listesi (Kare listesi formatında).
        """
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise FileNotFoundError(f"Video dosyası açılamadı: {video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_index = 0
        all_frames_detections = []

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            detections, current_frame = self.process_video_frame(
                frame=frame,
                frame_index=frame_index,
                fps=fps,
                analysis_id=analysis_id
            )
            
            all_frames_detections.append(detections)
            
            # Eğer dışarıdan bir işlem hattı (Zeynep -> Fuat) bağlandıysa anlık tetikle
            if on_frame_processed is not None:
                on_frame_processed(detections, current_frame)

            frame_index += 1

        cap.release()
        return all_frames_detections