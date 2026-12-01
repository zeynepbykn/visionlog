# VisionLog

Bölge Tabanlı İş Güvenliği Olay Tespit ve İnceleme Platformu.

## Kapsam ve mevcut durum (2 Aralık 2026)

Ders prototipi, kullanımına izin verilen MP4 kayıtlarını yerel ortamda analiz etmek
için geliştirilmektedir. Planlanan ilk olay zinciri; kişi tespiti ve takibi, tanımlı
bölgenin kontrolü, olayın kanıt görüntüsüyle kaydı ve web arayüzünde incelenmesidir.
Baret ve bölgedeki kişi kapasitesi de proje kapsamındaki kurallardır. Gerçek fabrika
kurulumu ve canlı IP kamera bağlantısı bu dönem prototipinin tamamlanmış işlevleri
değildir; fabrika kayıtlarıyla olası pilot, gerekli izinler sağlanırsa ayrıca yapılır.

`integration/first-flow` dalında takip, bölge hesabı, olay motoru, API,
veritabanı ve analiz worker'ı birleştirilmiştir. Yerel PostgreSQL'de izinli,
kişi içeren MP4 ile video yükleme → bölge → analiz → olay → kanıt API akışı
doğrulandı. Tarayıcıdaki uçtan uca tıklama akışı ayrıca kontrol edilmelidir.
`integration/first-flow` dalına video oynatma/çizim ayrımı, kanıtta bölge çizgisi
ve yerel olay değerlendirme kaydı da alınmıştır. Bu `feat/user-login` dalı yerel
kullanıcı girişi ve temel rol denetimi ekler. Baret modeli bağlantısı ve işletme
bazında veri ayrımı henüz tamamlanmamıştır.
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

Mevcut yerel veritabanında olay değerlendirme alanları için
`backend/app/db/migrations/001_event_review.sql`, analizli video kareleri için
`backend/app/db/migrations/002_analysis_frames.sql`, kullanıcı girişi için
`backend/app/db/migrations/003_user_login.sql` bir kez uygulanır. Yeni kurulumda
bu tablolar `backend/app/db/schema.sql` içinde bulunur. Yerel prototipte giriş
ve temel rol denetimi vardır; işletme bazında veri ayrımı henüz uygulanmamıştır.
