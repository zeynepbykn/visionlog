# Arayüz kaynakları

Arayüz kaynaklarının düzeni:

- `components/`: Zeynep'in `VideoZoneSetup.vue` dosyası yerel MP4 önizleme,
  bölge çizimi, video yükleme ve bölge kaydetme düğmelerini içerir. Fuat'ın
  olay listesi ve kanıt inceleme bileşenleri henüz eklenmemiştir.
- `services/`: `api.js` içinde `/health`, `POST /api/videos` ve
  `POST /api/videos/{video_id}/zones` istekleri bulunur. Son ikisi Sude'nin ayrı
  dalındaki API ile henüz uçtan uca doğrulanmamıştır.
- `views/`: Gerekirse bu bileşenlerin birleştirileceği analiz ekranı.

İlk sürüm için çok sayıda sayfa veya ek durum yönetimi kütüphanesi gerekmez.
