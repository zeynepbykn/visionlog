import os
from ultralytics import YOLO
from roboflow import Roboflow

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def run_training():
    api_key = os.getenv("ROBOFLOW_API_KEY")
    if not api_key:
        raise ValueError(
            "ROBOFLOW_API_KEY bulunamadi! Lutfen .env dosyasina veya ortam degiskenlerine ekleyin."
        )

    rf = Roboflow(api_key=api_key)
    project = rf.workspace("beyondcooding-dinyf").project("person2-2zzci")
    version = project.version(1)
    dataset = version.download("yolov8")

    model = YOLO("yolov8n.pt")

    model.train(
        data=f"{dataset.location}/data.yaml",
        epochs=3,
        imgsz=640,
        batch=16,
        project="runs/detect/helmet_runs",
        name="local_smoke_test",
    )
    print("--- Egitim basariyla tamamlandi! ---")


if __name__ == "__main__":
    run_training()