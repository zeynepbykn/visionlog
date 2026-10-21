from ultralytics import YOLO
from roboflow import Roboflow

def run_training():
    # 1. Roboflow'dan veri setini çek
    rf = Roboflow(api_key="8yD7U2xegT23XijY2ZRZ")
    project = rf.workspace("beyondcooding-dinyf").project("person2-2zzci")
    version = project.version(1)
    dataset = version.download("yolov8")

    # 2. YOLOv8 Nano modelini yükle
    model = YOLO("yolov8n.pt")

    # 3. Eğitimi başlat (Yerel test için 3 epoch yapabilirsin)
    results = model.train(
        data=f"{dataset.location}/data.yaml",
        epochs=3,
        imgsz=640,
        batch=16,
        project="runs/detect/helmet_runs",
        name="local_smoke_test"
    )
    print("--- Yerel eğitim başarıyla tamamlandı! ---")

if __name__ == "__main__":
    run_training()