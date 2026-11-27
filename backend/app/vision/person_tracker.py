"""
=============================================================================
VISIONLOG PROJESİ — KİŞİ TESPİT, TAKİP VE BARET EŞLEŞTİRME MODÜLÜ
=============================================================================
Sorumlu: Kişi 2 (Video, Tespit, Takip ve Kişi-Baret Eşleştirme)
=============================================================================
"""

from typing import List, Dict, Any, Tuple
import cv2
from ultralytics import YOLO


class PersonTracker:
    """
    Kişi Tespiti, ByteTrack Takibi, Baret Eşleştirmesi ve Kare Aktarım Sınıfı
    """
    
    def __init__(self, model_path: str = "yolov8n.pt"):
        # -------------------------------------------------------------------
        # [2. GÜN GÖREVİ]: YOLOv8 Modelini Yükleme
        # COCO veri seti altyapısı sayesinde insan (person) tespit yeteneği hazır gelir.
        # -------------------------------------------------------------------
        self.model = YOLO(model_path)

    def _is_helmet_on_head(self, person_bbox: List[float], helmet_bbox: List[float]) -> bool:
        """
        [4. GÜN GÖREVİ]: Baret-Kişi Eşleştirme Mantığı
        ---------------------------------------------------------------------
        Verilen baret kutusunun, tespit edilen kişinin üst kafa bölgesinde 
        olup olmadığını kontrol eder.
        
        person_bbox: [sol, üst, sağ, alt] (Normalize 0-1)
        helmet_bbox: [sol, üst, sağ, alt] (Normalize 0-1)
        """
        p_left, p_top, p_right, p_bottom = person_bbox
        h_left, h_top, h_right, h_bottom = helmet_bbox

        # Kişinin kafa bölgesini temsil eden üst %35'lik alanı hesaplıyoruz
        person_height = p_bottom - p_top
        head_bottom = p_top + (person_height * 0.35)

        # Baretin orta noktası (center_x, center_y)
        h_center_x = (h_left + h_right) / 2.0
        h_center_y = (h_top + h_bottom) / 2.0

        # Baretin orta noktası kişinin kafa bölgesi sınırları içinde mi?
        is_inside_x = p_left <= h_center_x <= p_right
        is_inside_y = p_top <= h_center_y <= head_bottom

        return is_inside_x and is_inside_y

    def process_video_frame(
        self, 
        frame, 
        frame_number: int, 
        fps: float, 
        helmet_detections: List[List[float]] = None
    ) -> Tuple[List[Dict[str, Any]], Any]:
        """
        Tek bir video karesini analiz eder, kişileri tespit eder ve (varsa) baretlerle eşleştirir.
        
        helmet_detections: Beyza'nın (Kişi 1) baret modelinden gelen [[sol, üst, sağ, alt], ...] listesi.
        """
        
        # -------------------------------------------------------------------
        # [3. GÜN GÖREVİ]: Güvenli Çıkış (Boş Kare / Video Sonu Kontrolü)
        # -------------------------------------------------------------------
        if frame is None:
            return [], None

        height, width, _ = frame.shape
        
        # -------------------------------------------------------------------
        # [2. GÜN GÖREVİ]: Saniye Bilgisi Hesaplama
        # -------------------------------------------------------------------
        timestamp_seconds = frame_number / fps if fps > 0 else 0.0
        
        # -------------------------------------------------------------------
        # [2. GÜN GÖREVİ]: YOLOv8 + ByteTrack Nesne Takibi
        # -------------------------------------------------------------------
        results = self.model.track(frame, persist=True, classes=[0], verbose=False)
        
        detections = []
        helmet_list = helmet_detections if helmet_detections is not None else []
        
        if results and len(results) > 0 and results[0].boxes is not None:
            boxes = results[0].boxes
            
            for box in boxes:
                xyxy = box.xyxy[0].tolist()
                
                # [2. GÜN GÖREVİ]: ByteTrack Takip Kimliği (Track ID)
                track_id = int(box.id[0]) if box.id is not None else -1
                
                # -----------------------------------------------------------
                # [2. GÜN GÖREVİ]: Koordinat Normalizasyonu (0 - 1 Aralığı)
                # -----------------------------------------------------------
                normalized_bbox = [
                    round(xyxy[0] / width, 4),   # sol (x_min)
                    round(xyxy[1] / height, 4),  # üst (y_min)
                    round(xyxy[2] / width, 4),   # sağ (x_max)
                    round(xyxy[3] / height, 4)   # alt (y_max)
                ]
                
                # -----------------------------------------------------------
                # [4. GÜN GÖREVİ]: Baret Eşleştirme Kontrolü
                # Gelen baret kutularından en az biri bu kişinin kafasında mı?
                # -----------------------------------------------------------
                has_helmet = False
                for h_bbox in helmet_list:
                    if self._is_helmet_on_head(normalized_bbox, h_bbox):
                        has_helmet = True
                        break

                # Ortak Sözleşmeye Uygun Tespit Sözlüğü (has_helmet eklendi)
                detections.append({
                    "frame_number": frame_number,
                    "timestamp_seconds": round(timestamp_seconds, 2),
                    "track_id": track_id,
                    "bbox": normalized_bbox,
                    "has_helmet": has_helmet  # [4. Gün Eklememesi]
                })
                
        # -------------------------------------------------------------------
        # [3. GÜN GÖREVİ]: Kanıt Görüntüsü Aktarımı (Frame Return)
        # -------------------------------------------------------------------
        return detections, frame