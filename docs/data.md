# Veri kaynakları ve test ayrımı

## Eğitim

- **Veri Kaynağı ve Kullanım Koşulları:** Roboflow Universe üzerinden açık erişimli proje/geliştirme koşulları kapsamında temin edilen [`beyondcooding-dinyf/person2-2zzci` (Sürüm `v1`)](https://universe.roboflow.com/beyondcooding-dinyf/person2-2zzci/dataset/1) veri kümesi YOLOv8 formatında indirilerek doğrulandı. Telif ve boyut kuralları gereği veri kümesi görselleri ve eğitilmiş ağırlık dosyası (`best.pt`) Git deposuna yüklenmez; ağırlık dosyası ekip paylaşım alanı üzerinden iletilir.
- **Sınıf Adları ve `helmet_status` Sözleşme Uyumu:** Veri kümesinde yalnızca iki etiket sınıfı bulunmaktadır:
  - `0`: `helmet`
  - `1`: `person`
  - Veri kümesinde ayrı bir `no_helmet` sınıfı **bulunmamaktadır**. Ortak entegrasyon sözleşmesindeki (`docs/contracts.md`) `helmet_status` alanı (`"helmet"` / `"no_helmet"` / `"unknown"`) gereği, baret saptanmaması tek başına `"no_helmet"` olarak etiketlenmez; model çalışmadığında, uzak/küçük nesnede, örtülmede veya düşük güven skorunda **`"unknown"`** değeri döndürülür.
- **Eğitim Kurulumu ve Ölçüm Dayanağı:** Google Colab (T4 GPU) ortamında yürütülen ilk eğitim çalışmasında `yolov8n.pt` başlangıç ağırlıkları, `imgsz=640` ve `batch=16` ayarları kullanılmış; `beyondcooding-dinyf/person2-2zzci` (`v1`) veri kümesinin doğrulama (`valid`) ayrımı üzerinde **%91,5 mAP50** sonucu ölçülmüştür.
- **Bilinen Sınırlar ve Zorlayıcı Örnekler:**
  - **Ayrı `no_helmet` sınıfının olmaması:** Model yalnızca `helmet` ve `person` tespiti yapabildiğinden başı açık kişiyi doğrudan `"no_helmet"` olarak sınıflandıramaz.
  - **Uzak, küçük veya örtülü (occlusion) kişiler:** Kamera açısından uzak kalan, kısmen engellenen veya düşük çözünürlüklü baş bölgelerinde baret tespit edilemeyebilir.
  - **Açı ve aydınlatma farkları:** Ters ışık, yoğun gölge veya standart dışı kamera açılarında güven skoru düşebilir; bu belirsiz durumların tamamı yanlış ihlal üretmemek için `"unknown"` olarak ele alınır.
- **Güvenlik ve Entegrasyon Durumu:** `backend/scripts/train.py` içindeki açık API anahtarı kaldırılarak ortam değişkenine (`ROBOFLOW_API_KEY` / `backend/.env`) taşınmıştır; anahtar değeri hiçbir dosyada yer almaz. Model eğitim ve ölçüm aşamasındadır; henüz uygulamanın canlı analiz ve yasak bölge zincirine bağlı değildir.

## Videolar

Videolar Git'e yüklenmez. Her video için aşağıdakileri kaydedin:

| Kimlik | Kaynak/izin | Çekim oturumu | Geliştirme/test | Beklenen olay/zaman |
| --- | --- | --- | --- | --- |
| Doldurulacak | | | | |

YouTube'da bulunması indirme/kullanım izni değildir. Katılımcı iznini kontrol
edin; ham kişisel verileri depoya koymayın. Aynı klibin yakın karelerini
eğitim ve teste dağıtmayın. Test kayıtlarını ayar seçmek için kullanmayın.