# Eğitim ve değerlendirme

## Baret Tespiti Eğitim Betiği (`backend/scripts/train.py`)
Bu dizin, VisionLog projesi kapsamında baret (`helmet`) ve kişi (`person`) tespiti için YOLOv8n modelinin eğitim ve doğrulama kurulumunu içerir.

## 1. Kurulum

Proje kök dizininde temiz bir sanal ortam oluşturup eğitim bağımlılıklarını yükleyin:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -r backend/requirements-train.txt
```
### Doğrulanan Paket Sürümleri
- Python: `3.14.2` (yerel doğrulama) / `3.10+` (Google Colab)
- `ultralytics`: `8.4.183`
- `roboflow`: `1.7.1`
- `python-dotenv`: `1.2.4`


## 2. Ortam Değişkeni (`ROBOFLOW_API_KEY`)

API anahtarını hiçbir kaynak dosyaya yazmayın. Anahtarı yerel olarak `backend/.env` dosyasına (Git dışındadır) veya doğrudan kabuk ortam değişkenine tanımlayın:

```bash
# backend/.env örneği:
ROBOFLOW_API_KEY=your_api_key_here
```

## 3. Doğrulama ve Çalıştırma

Tam eğitimi başlatmadan bağımlılıkların ve API anahtarının doğru okunduğunu test etmek için:

```bash
python backend/scripts/train.py --check
```

Eğitimi başlatmak için (GPU ortamı önerilir):

```bash
python backend/scripts/train.py
```

## 4. Çıktılar ve Git Kuralları

* **Veri Kümesi Konumu:** Betik, veri kümesini `.gitignore` kapsamındaki `datasets/person2-2zzci-1/` dizinine indirir.
* **Eğitim Çıktı Yolu:** Ağırlık dosyaları `runs/detect/helmet_runs/local_smoke_test/weights/best.pt` konumunda oluşturulur.
* **Klasör Adı Değişimi:** Aynı `name` parametresiyle birden fazla çalıştırma yapıldığında veya farklı bir deney adı verildiğinde Ultralytics çıktı klasörünü otomatik numaralandırır (ör. `local_smoke_test2`, `local_smoke_test3` veya `runs/detect/helmet_runs/<deney_adi>/weights/best.pt`).
* **Git Dışı Dosyalar:** `datasets/`, `runs/`, `artifacts/` dizinleri ve `.pt` uzantılı model ağırlıkları Git deposuna eklenmez; `best.pt` ortak Google Drive üzerinden paylaşılır.