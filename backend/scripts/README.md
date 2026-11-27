# Eğitim ve değerlendirme

## Baret Tespiti Eğitim Betiği (`backend/scripts/train.py`)

* **Çalıştırma Komutu:**
  ```bash
  python backend/scripts/train.py
  ```
  *(Çalıştırmadan önce `backend/.env` dosyasında veya yerel ortam değişkenlerinde `ROBOFLOW_API_KEY` tanımlı olmalıdır.)*
* **Veri Kaynağı:** Roboflow Universe `beyondcooding-dinyf/person2-2zzci` (`v1`), YOLOv8 formatı (ayrıntılar ve kullanım koşulları `docs/data.md` içinde doğrulandı).
* **Sınıflar:**
  * `0`: `helmet`
  * `1`: `person`
  * Veri kümesinde ayrı bir `no_helmet` sınıfı yoktur.
* **Paket Sürümleri:** Python 3.10+, `ultralytics` (YOLOv8), `roboflow`, `python-dotenv`.
* **Eğitim Ayarları ve Çıktı Yeri:** `yolov8n.pt` başlangıç modeliyle `imgsz=640`, `batch=16` ayarları kullanılmıştır. Eğitim çıktıları yerel `runs/` (ağırlık dosyası: `runs/detect/train/weights/best.pt`) ve `artifacts/` dizinlerinde tutulur; Git'e eklenmez ve ekip paylaşım alanı üzerinden iletilir.

## İlk Deneme Ölçümü ve Model Sınırları

* **Ölçüm Yöntemi:** Model başarımı, veri kümesinin doğrulama (`valid`) ayrımı üzerinde Ultralytics doğrulama çıktılarındaki **mAP50**, **mAP50-95**, **Precision** ve **Recall** metrikleriyle ölçülür.
* **Deneme Sonucu:** Google Colab (T4 GPU) üzerinde tamamlanan ilk eğitim denemesinde doğrulama setinde **%91.5 mAP50** elde edilmiştir. Model henüz uçtan uca yasak bölge zincirine bağlı değildir.
* **Bilinen Sınırlar:** Veri kümesinde ayrı bir `no_helmet` etiketi bulunmadığından ve kamera açısından uzak, küçük veya örtülü başlarda baret kaçırılabileceğinden **"baret saptanmadı = kesin baretsiz (`no_helmet`)"** çıkarımı yapılmamalıdır. Belirsiz durumlar `docs/contracts.md` sözleşmesine uygun olarak **`unknown`** statüsünde değerlendirilmelidir.

## Yerel Dizin ve Değerlendirme Kuralları

Model ağırlıkları `artifacts/`, eğitim çıktıları `runs/`, veri setleri `datasets/` altında yerel tutulabilir; Git'e eklenmez. Dosya yollarını argüman veya ayar ile alın; kişisel bilgisayar yolunu kodun içine sabitlemeyin. API anahtarlarını da kodun içine yazmayın; yerel ortam değişkeninden okuyun.

Geliştirme/test çekimlerini oturum bazında ayırın. Test verisiyle eşik seçmeyin.

Model ağırlıkları `artifacts/`, eğitim çıktıları `runs/`, veri setleri `datasets/`
altında yerel tutulabilir; Git'e eklenmez. Dosya yollarını argüman veya ayar ile
alın; kişisel bilgisayar yolunu kodun içine sabitlemeyin.
API anahtarlarını da kodun içine yazmayın; yerel ortam değişkeninden okuyun.

Geliştirme/test çekimlerini oturum bazında ayırın. Test verisiyle eşik seçmeyin.
