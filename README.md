# VisionLog

Bölge Tabanlı İş Güvenliği Olay Tespit ve İnceleme Platformu.

## Kapsam ve mevcut durum (30 Kasım 2026)

Ders prototipi, kullanımına izin verilen MP4 kayıtlarını yerel ortamda analiz etmek
için geliştirilmektedir. Planlanan ilk olay zinciri; kişi tespiti ve takibi, tanımlı
bölgenin kontrolü, olayın kanıt görüntüsüyle kaydı ve web arayüzünde incelenmesidir.
Baret ve bölgedeki kişi kapasitesi de proje kapsamındaki kurallardır. Gerçek fabrika
kurulumu ve canlı IP kamera bağlantısı bu dönem prototipinin tamamlanmış işlevleri
değildir; fabrika kayıtlarıyla olası pilot, gerekli izinler sağlanırsa ayrıca yapılır.

`main` dalında `/health` API'si ve kişi tespiti/takibi için ilk kod bulunur.
`integration/first-flow` dalında Kübra'nın sözleşme biçimindeki kare çıktısı ve
performans testleri vardır. Bu dalda bölge hesabı ve olay motoru henüz birleşmemiştir.
Bölge geometrisi, kişi sayımı, testler ve yerel MP4 önizleme/bölge çizimi
Zeynep'in `feat/zeynep-zone-geometry` dalındadır; henüz `main`e alınmamıştır.
Bu dalın arayüzünde video yükleme ve bölge kaydetme API istekleri de bulunur;
Sude'nin API/PostgreSQL çalışması ayrı dalda olduğu için bu isteklerin gerçek
veritabanıyla uçtan uca çalıştığı henüz doğrulanmamıştır. Olay oluşturma ve web
ekranına kayıt zinciri, baret modeli eğitimi ve kullanıcı yetkilendirmesi
doğrulanmış uçtan uca işlevler değildir.
[Ortak veri sözleşmesindeki](docs/contracts.md) alan adları ve açık
entegrasyon işleri kod yazmadan önce okunmalıdır.

## Klasörler ve sorumlular

| Yer | Planlanan iş / sorumlu |
| --- | --- |
| `backend/scripts/` | Veri hazırlama, baret modeli ve değerlendirme — Beiza Achmet |
| `backend/app/vision/` | MP4 okuma, kişi tespiti ve takip; ByteTrack seçimini doğrulama — Kübra Topcu |
| `backend/app/rules/geometry.py` | Zeynep dalında bölge geometrisi ve anlık kişi sayımı — Zeynep Baykan |
| `backend/app/rules/` içindeki olay modülleri | Zamansal kurallar ve olay oluşturma — Fuat Efe Özdemir |
| `backend/app/api/`, `db/`, `worker/` | FastAPI, PostgreSQL, analiz işi ve kayıt API'leri — Sude Özbay |
| `frontend/src/components/VideoZoneSetup.vue` | Zeynep dalında MP4 önizleme, bölge çizimi, video yükleme ve bölge kaydetme istekleri — Zeynep Baykan |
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
