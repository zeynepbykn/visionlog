import argparse
import os
from pathlib import Path

from dotenv import load_dotenv
from roboflow import Roboflow
from ultralytics import YOLO


def main() -> None:
    parser = argparse.ArgumentParser(description="YOLOv8 baret modeli eğitim betiği")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Bağımlılıkları ve ROBOFLOW_API_KEY ortam değişkenini doğrulayıp çıkar.",
    )
    args = parser.parse_args()

    # Önce kök dizindeki, yoksa backend/.env içindeki ortam değişkenlerini yükle
    load_dotenv()
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")

    api_key = os.getenv("ROBOFLOW_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ROBOFLOW_API_KEY tanımlı değil. Ortam değişkeni olarak veya backend/.env içinde tanımlayın."
        )

    if args.check:
        print("Doğrulama başarılı: bağımlılıklar yüklü ve ROBOFLOW_API_KEY ortamdan okundu.")
        return

    dataset_dir = Path("datasets/person2-2zzci-1")
    rf = Roboflow(api_key=api_key)
    project = rf.workspace("beyondcooding-dinyf").project("person2-2zzci")
    version = project.version(1)
    dataset = version.download("yolov8", location=str(dataset_dir))

    model = YOLO("yolov8n.pt")
    model.train(
        data=f"{dataset.location}/data.yaml",
        epochs=50,
        imgsz=640,
        batch=16,
        project="runs/detect/helmet_runs",
        name="local_smoke_test",
    )


if __name__ == "__main__":
    main()