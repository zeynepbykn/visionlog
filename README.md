# VisionLog

Bölge Tabanlı İş Güvenliği Olay Tespit ve İnceleme Platformu.

## Mevcut durum

Bu depo başlangıç iskeletidir. Model eğitimi, video analizi, veritabanı
bağlantısı ve kullanıcı yetkilendirmesi henüz geliştirilmemiştir.
Bu dönem kayıtlı videolarla çalışılacaktır; canlı kamera entegrasyonu yoktur.

## Dizinler ve sorumluluklar

| Dizin | İçerik / sorumlu |
| --- | --- |
| `backend/app/vision/` | Video, tespit, takip — kişi 2 |
| `backend/app/rules/` | Bölge ve olay mantığı — kişi 3 |
| `backend/app/api/`, `db/`, `worker/` | API, kayıt ve işçi — kişi 4 |
| `backend/scripts/` | Eğitim ve değerlendirme — kişi 1 |
| `backend/tests/` | Her modülün testleri — tüm ekip |
| `frontend/` | Vue arayüzü — kişi 5 |
| `docs/` | Ortak kararlar, görevler ve fizibilite kanıtları |

Başlangıç: [Kurulum](docs/setup.md) → [Veri sözleşmesi](docs/contracts.md)
→ [İlk üç gün](docs/tasks.md) → [Git çalışma düzeni](CONTRIBUTING.md).

**Son teslim: 4 Kasım 2026. Çalışan prototip hedefi: 30 Ekim.**
Videoları, veri setlerini, ağırlıkları ve gerçek şifreleri Git'e göndermeyin.
