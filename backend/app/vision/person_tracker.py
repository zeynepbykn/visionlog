"""
=============================================================================
VISIONLOG PROJESİ — KİŞİ TESPİT VE BYTETRACK TAKİP MODÜLÜ
=============================================================================
Sorumlu       : Kübra (Kişi 2 — Video İşleme, Tespit ve Takip)
Sözleşme      : docs/contracts.md (Takip -> Bölge Hesabı Kare Zarfı)
Görevi        : MP4 video karelerindeki insanları YOLOv8 ile tespit etmek,
                ByteTrack ile takip etmek ve koordinatları [0, 1] aralığına
                normalize ederek ortak sözleşme formatında döndürmektir.
=============================================================================
"""

from typing import List, Dict, Any, Tuple, Callable, Optional
import cv2
from ultralytics import YOLO


class PersonTracker:
    """
    Videodaki kişileri tespit eden ve kareler boyunca takip kimliği (track_id)
    atayan ana bilgisayarlı görü sınıfı.
    """

    def __init__(self, model_path: str = "yolov8n.pt"):
        """
        YOLOv8 modelini belleğe yükler.

        Parametreler:
            model_path (str): Kullanılacak YOLO ağırlık dosyasının yolu.
                              Varsayılan olarak hızlı çıkarım için 'yolov8n.pt' seçilmiştir.
        """
        self.model = YOLO(model_path)

    def process_video_frame(
        self,
        frame,
        frame_index: int,
        fps: float,
        analysis_id: int = 1
    ) -> Tuple[Dict[str, Any], Any]:
        """
        Tek bir video karesini işler ve docs/contracts.md sözleşmesindeki
        'Takip -> bölge hesabı: hedef kare verisi' zarfını üretir.

        Parametreler:
            frame        : OpenCV ile okunan ham video karesi (BGR formatında numpy dizisi).
            frame_index  : Sıfırdan başlayan kare sıra numarası.
            fps          : Videonun saniyedeki kare hızı (Frames Per Second).
            analysis_id  : Veritabanındaki analiz kaydının benzersiz kimliği.

        Dönüş Değerleri:
            Tuple[Dict[str, Any], Any]:
                1. Sözleşmeye uygun kare zarfı sözlüğü:
                   {
                       "analysis_id": int,
                       "frame_index": int,
                       "timestamp_s": float,
                       "tracks": [
                           {
                               "track_id": int | None,
                               "bbox_xyxy": [sol, ust, sag, alt],
                               "helmet_status": "unknown"
                           }
                       ]
                   }
                2. Olay motorunun ihlal anında kanıt görseli kaydedebilmesi için ham 'frame'.
        """
        # Video zaman damgası (saniye): Bilgisayar hızından bağımsız olarak video FPS'ine göre hesaplanır
        timestamp_s = round(frame_index / fps, 2) if fps > 0 else 0.0

        # docs/contracts.md sözleşmesinde tanımlanan standart kare zarfı şablonu
        frame_payload: Dict[str, Any] = {
            "analysis_id": analysis_id,
            "frame_index": frame_index,
            "timestamp_s": timestamp_s,
            "tracks": []
        }

        # Güvenlik kontrolü: Boş veya bozuk kare gelirse çökmeden boş zarf döndür
        if frame is None:
            return frame_payload, None

        # Görüntünün piksel cinsinden yüksekliğini ve genişliğini al
        height, width, _ = frame.shape

        # YOLOv8 + ByteTrack ile nesne tespiti ve takibi:
        # - persist=True            : Kareler arasında nesne kimliklerini (ID) korur
        # - classes=[0]             : COCO veri setinde yalnızca '0' (person / insan) sınıfını süzer
        # - tracker="bytetrack.yaml": Takip algoritması olarak açıkça ByteTrack seçilir
        # - verbose=False           : Terminal ekranını gereksiz loglarla doldurmaz
        results = self.model.track(
            frame,
            persist=True,
            classes=[0],
            tracker="bytetrack.yaml",
            verbose=False
        )

        # Karede en az bir tespit kutusu varsa döngüyle işle
        if results and len(results) > 0 and results[0].boxes is not None:
            boxes = results[0].boxes

            for box in boxes:
                # Sözleşme Kuralı (contracts.md):
                # Kararlı takip kimliği henüz oluşmadıysa '-1' değil 'None' (JSON: null) atanır.
                # Böylece bu kişi bölgedeki anlık kişi sayısına (person_count) katılır,
                # ancak kişi bazlı süreklilik olayında aynı kişiymiş gibi birleştirilmez.
                track_id = int(box.id[0]) if box.id is not None else None

                # Piksel cinsinden sınırlayıcı kutu koordinatlarını al: [x_min, y_min, x_max, y_max]
                xyxy = box.xyxy[0].tolist()

                # Koordinat Normalizasyonu:
                # Piksel değerlerini genişlik ve yüksekliğe bölerek [0.0, 1.0] aralığına indirger.
                # max(0.0, min(1.0, ...)) ile görüntü sınırları dışına taşmalar engellenir.
                normalized_bbox = [
                    round(max(0.0, min(1.0, xyxy[0] / width)), 4),   # sol (x_min)
                    round(max(0.0, min(1.0, xyxy[1] / height)), 4),  # üst (y_min)
                    round(max(0.0, min(1.0, xyxy[2] / width)), 4),   # sağ (x_max)
                    round(max(0.0, min(1.0, xyxy[3] / height)), 4)   # alt (y_max)
                ]

                # Kişi tespit kaydını kare zarfının 'tracks' listesine ekle.
                # Baret modeli henüz sisteme entegre edilmediği için sözleşme gereği 'unknown' atanır.
                frame_payload["tracks"].append({
                    "track_id": track_id,
                    "bbox_xyxy": normalized_bbox,
                    "helmet_status": "unknown"
                })

        return frame_payload, frame

    def analyze_video(
        self,
        video_path: str,
        analysis_id: int = 1,
        on_frame_processed: Optional[Callable[[Dict[str, Any], Any], None]] = None
    ) -> List[Dict[str, Any]]:
        """
        Sude'nin API / arka plan işçisi (worker) ve ortak entegrasyon hattı için
        uçtan uca MP4 okuma ve takip döngüsü.

        Parametreler:
            video_path         : Analiz edilecek MP4 dosyasının yerel disk yolu.
            analysis_id        : Başlatılan analiz kaydının veritabanı kimliği.
            on_frame_processed : Her kare işlendiğinde Zeynep (geometri) ve Fuat (olay motoru)
                                 adımlarını anlık tetiklemek için opsiyonel geri çağırma işlevi.

        Dönüş Değeri:
            List[Dict[str, Any]]: Videodaki tüm karelerin sözleşme uyumlu zarf listesi.
        """
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise FileNotFoundError(f"Video dosyası açılamadı veya bulunamadı: {video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_index = 0
        all_frames_data: List[Dict[str, Any]] = []

        while cap.isOpened():
            ret, frame = cap.read()
            # Video sonuna ulaşıldıysa döngüyü sonlandır
            if not ret:
                break

            # Mevcut kareyi işle ve sözleşme zarfını üret
            frame_payload, current_frame = self.process_video_frame(
                frame=frame,
                frame_index=frame_index,
                fps=fps,
                analysis_id=analysis_id
            )

            all_frames_data.append(frame_payload)

            # Dışarıdan bir işlem hattı (Zeynep -> Fuat) bağlandıysa anlık olarak çalıştır
            if on_frame_processed is not None:
                on_frame_processed(frame_payload, current_frame)

            frame_index += 1

        # Video kaynağını serbest bırak
        cap.release()
        return all_frames_data