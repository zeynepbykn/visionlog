# VisionLog

Bölge Tabanlı İş Güvenliği Olay Tespit ve İnceleme Platformu.

## Kapsam ve mevcut durum (30 Kasım 2026)

Ders prototipi, kullanımına izin verilen MP4 kayıtlarını yerel ortamda analiz etmek
için geliştirilmektedir. Planlanan ilk olay zinciri; kişi tespiti ve takibi, tanımlı
bölgenin kontrolü, olayın kanıt görüntüsüyle kaydı ve web arayüzünde incelenmesidir.
Baret ve bölgedeki kişi kapasitesi de proje kapsamındaki kurallardır. Gerçek fabrika
kurulumu ve canlı IP kamera bağlantısı bu dönem prototipinin tamamlanmış işlevleri
değildir; fabrika kayıtlarıyla olası pilot, gerekli izinler sağlanırsa ayrıca yapılır.

`integration/first-flow` dalında takip, bölge hesabı, olay motoru, API ve
veritabanı modülleri birleştirilmiştir. `feat/first-flow-wiring` dalı bunların
arasına analiz worker'ını, olay/kanıt kaydını ve analiz/olay arayüz bağlantılarını
ekler. Yerel PostgreSQL üzerinde sahte kişi kareleriyle olay ve kanıt akışı,
sentetik MP4 ile gerçek modelin analiz işini tamamlaması test edildi. Gerçek
kişinin yasak bölgeye girdiği izinli bir klip ve tarayıcı akışı henüz
doğrulanmadı. Baret modeli bağlantısı,
kullanıcı yetkilendirmesi ve gerçek görüntüler için güvenli erişim de açıktır.
[Ortak veri sözleşmesindeki](docs/contracts.md) alan adları ve açık
entegrasyon işleri kod yazmadan önce okunmalıdır.

## Klasörler ve sorumlular

| Yer | Planlanan iş / sorumlu |
| --- | --- |
| `backend/scripts/` | Veri hazırlama, baret modeli ve değerlendirme — Beiza Achmet |
| `backend/app/vision/` | MP4 okuma, kişi tespiti ve ByteTrack takibi — Kübra Topcu |
| `backend/app/rules/geometry.py` | Bölge geometrisi ve anlık kişi sayımı — Zeynep Baykan |
| `backend/app/rules/` içindeki olay modülleri | Zamansal kurallar ve olay oluşturma — Fuat Efe Özdemir |
| `backend/app/api/`, `db/`, `worker/` | FastAPI, PostgreSQL, analiz işi ve kayıt API'leri — Sude Özbay |
| `frontend/src/components/VideoZoneSetup.vue` | MP4 önizleme, bölge çizimi, video yükleme ve bölge kaydetme istekleri — Zeynep Baykan |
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
