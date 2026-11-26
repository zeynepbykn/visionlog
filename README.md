# VisionLog

Bölge Tabanlı İş Güvenliği Olay Tespit ve İnceleme Platformu.

## Kapsam ve mevcut durum (27 Kasım 2026)

Ders prototipi, kullanımına izin verilen MP4 kayıtlarını yerel ortamda analiz etmek
için geliştirilmektedir. Planlanan ilk olay zinciri; kişi tespiti ve takibi, tanımlı
bölgenin kontrolü, olayın kanıt görüntüsüyle kaydı ve web arayüzünde incelenmesidir.
Baret ve bölgedeki kişi kapasitesi de proje kapsamındaki kurallardır. Gerçek fabrika
kurulumu ve canlı IP kamera bağlantısı bu dönem prototipinin tamamlanmış işlevleri
değildir; fabrika kayıtlarıyla olası pilot, gerekli izinler sağlanırsa ayrıca yapılır.

Depoda `/health` API'si, kişi tespiti/takibi için ilk kod, bölge geometrisi,
kişi sayımı ve testler ile **yerel** MP4 önizleme/bölge çizimi vardır. Video
önizleme ekranından sunucuya yüklenmez;
olay oluşturma ve web ekranına kaydetme zinciri henüz bağlanmamıştır. Sude'nin
API/PostgreSQL çalışması ayrı bir daldadır; `main`de tamamlanmış API olarak
gösterilmez. Baret modeli eğitimi ve kullanıcı yetkilendirmesi de doğrulanmış
uçtan uca işlevler değildir. [Ortak veri sözleşmesindeki](docs/contracts.md)
alan adları ve açık entegrasyon işleri kod yazmadan önce okunmalıdır.

## Klasörler ve sorumlular

| Yer | Planlanan iş / sorumlu |
| --- | --- |
| `backend/scripts/` | Veri hazırlama, baret modeli ve değerlendirme — Beiza Achmet |
| `backend/app/vision/` | MP4 okuma, kişi tespiti ve takip; ByteTrack seçimini doğrulama — Kübra Topcu |
| `backend/app/rules/geometry.py` | Bölge geometrisi ve anlık kişi sayımı — Zeynep Baykan |
| `backend/app/rules/` içindeki olay modülleri | Zamansal kurallar ve olay oluşturma — Fuat Efe Özdemir |
| `backend/app/api/`, `db/`, `worker/` | FastAPI, PostgreSQL, analiz işi ve kayıt API'leri — Sude Özbay |
| `frontend/src/components/VideoZoneSetup.vue` | Yerel MP4 önizleme ve bölge çizimi — Zeynep Baykan |
| `frontend/src/` içindeki diğer ekran ve servisler | Sunucuya yükleme/API bağlantıları — Sude ile Zeynep; olay listesi ve kanıt inceleme — Fuat |
| `backend/tests/` | Her üyenin kendi modülü için kontrolleri; bütünleşik testler — tüm ekip |
| `docs/` | Görev takibi, ortak kararlar, veri ve deneme kayıtları — tüm ekip |

Kod yazmadan önce: [veri sözleşmesi](docs/contracts.md) →
[Git çalışma düzeni](CONTRIBUTING.md) → [Windows kurulumu](docs/setup.md) →
[güncel görevler](docs/tasks.md).

## Ders teslimleri

Fizibilite raporu teslim edilmiştir. İsterler Raporu 24 Kasım–2 Aralık,
TEYDEB öneri dosyası 15–16 Aralık, sunum ve final raporu 22–30 Aralık 2026
takvimindedir. Haftalık geliştirme adımları [görev listesinde](docs/tasks.md)
tutulur.

Video dosyaları, veri kümeleri, model ağırlıkları ve gerçek şifreler Git'e eklenmez.
