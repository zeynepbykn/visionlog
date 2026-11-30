# Arayüz kaynakları

Arayüz kaynaklarının düzeni:

- `components/`: Zeynep'in `VideoZoneSetup.vue` dosyası yerel MP4 önizleme,
  bölge çizimi, video yükleme ve bölge kaydetme düğmelerini içerir. Fuat'ın
  `EventList.vue` ve `EventEvidencePanel.vue` bileşenleri `App.vue` içinde kullanılır.
- `services/`: `api.js` sağlık, video/bölge kaydı ve analiz başlatma/durum
  isteklerini; `eventsApi.js` olay listesi ve kanıt adresini içerir.
- `App.vue`: video ve bölge kaydından sonra analizi başlatır, durumu sorgular ve
  olay/kanıt bileşenlerini gösterir. Gerçek MP4 ile uçtan uca kontrol bekleniyor.

İlk sürüm için çok sayıda sayfa veya ek durum yönetimi kütüphanesi gerekmez.
