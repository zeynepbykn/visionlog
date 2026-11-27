# Veri kaynakları ve test ayrımı

## Eğitim

* **Veri Kaynağı ve Sürüm:** Roboflow Universe (`beyondcooding-dinyf/person2-2zzci`, Sürüm `v1`), YOLOv8 formatında indirilerek doğrulandı.
* **Kullanım Koşulları:** Roboflow Universe açık veri kümesi koşulları kapsamında yalnızca ders prototipi eğitim ve doğrulama amacıyla kullanılmaktadır. Veri kümesi görselleri ve eğitilmiş ağırlık dosyası (`best.pt`) Git deposuna yüklenmez; ekip paylaşım alanı üzerinden iletilir.
* **Sınıf Adları ve Etiket Kontrolü:** Veri kümesinde yalnızca iki sınıf bulunmaktadır:
  * `0`: `helmet`
  * `1`: `person`
  * Veri kümesinde ayrı bir `no-helmet` sınıfı **bulunmamaktadır**. Bu nedenle model çıktısında baret saptanmaması doğrudan "kesin baretsiz" olarak yorumlanmayacak; uzak nesne, örtülme veya düşük güven skoru durumları `belirsiz` (`var` / `yok` / `belirsiz`) olarak değerlendirilecektir.
  * **Sınıf Adları ve `helmet_status` Uyumu:** Veri kümesinde yalnızca iki sınıf bulunmaktadır:
  * `0`: `helmet`
  * `1`: `person`
  * Veri kümesinde ayrı bir `no_helmet` sınıfı **bulunmamaktadır**. Ortak entegrasyon sözleşmesindeki (`docs/contracts.md`) `helmet_status` alanı (`"helmet"` / `"no_helmet"` / `"unknown"`) gereği, baret saptanmaması tek başına `"no_helmet"` olarak etiketlenmeyecek; model çalışmadığında, uzak/küçük nesnede, örtülmede veya düşük güven skorunda **`"unknown"`** değeri kullanılacaktır.
* **Eğitim Ayarları ve Ölçüm Sonucu:** `yolov8n.pt` başlangıç modeliyle, `imgsz=640` ve `batch=16` ayarları kullanılarak Google Colab (T4 GPU) ortamında eğitim tamamlanmış ve doğrulama setinde **%91.5 mAP50** sonucu ölçülmüştür.
* **Güvenlik ve Entegrasyon Durumu:** `backend/scripts/train.py` içindeki açık API anahtarı kaldırılarak ortam değişkenine (`ROBOFLOW_API_KEY`) taşınmış ve önceki anahtar iptal edilmiştir. Model eğitim ve ölçüm aşamasındadır; henüz uçtan uca yasak bölge analiz zincirine bağlı değildir.

* **Deneme Sonucu ve Başarısız / Zorlayıcı Örnekler:** Google Colab (T4 GPU) üzerinde `yolov8n.pt` (`imgsz=640`, `batch=16`) ile yapılan ilk eğitim denemesinde doğrulama setinde **%91.5 mAP50** elde edilmiştir. Ancak model şu durumlarda başarısız veya yetersiz kalabilmektedir:
  * **Ayrı `no_helmet` sınıfının olmaması:** Veri kümesinde yalnızca `helmet` ve `person` etiketleri bulunduğundan model başı açık kişiyi doğrudan "baretsiz" olarak sınıflandıramaz.
  * **Uzak, küçük veya örtülü (occlusion) kişiler:** Kamera açısından uzak kalan, kısmen engellenen veya düşük çözünürlüklü baş bölgelerinde baret tespit edilemeyebilir.
  * **Açı ve aydınlatma farkları:** Ters ışık, yoğun gölge veya standart dışı kamera açılarında güven skoru düşebilir.
  * **Sözleşme Uyumu:** Bu başarısız/belirsiz örneklerin yanlış ihlal üretmemesi için `docs/contracts.md` sözleşmesine uygun olarak baret saptanmaması tek başına `"no_helmet"` sayılmayacak, belirsiz durumlar **`"unknown"`** olarak döndürülecektir.

## Videolar

Videolar Git'e yüklenmez. Her video için aşağıdakileri kaydedin:

| Kimlik | Kaynak/izin | Çekim oturumu | Geliştirme/test | Beklenen olay/zaman |
| --- | --- | --- | --- | --- |
| Doldurulacak | | | | |

YouTube'da bulunması indirme/kullanım izni değildir. Katılımcı iznini kontrol
edin; ham kişisel verileri depoya koymayın. Aynı klibin yakın karelerini
eğitim ve teste dağıtmayın. Test kayıtlarını ayar seçmek için kullanmayın.