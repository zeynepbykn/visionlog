# VisionLog arayüzü

Yöneticiler MP4 yükleyebilir, bölge çizebilir ve yasak giriş analizini
başlatabilir. Olay inceleyicisi (`event_reviewer`) değerlendirme kararını
ve notunu sunucuya kaydedebilir.

## Yerel kurulum

Node.js 22.12 veya üzeri gerekir. `frontend` klasöründe `npm ci` ile
bağımlılıkları kurun, ardından `npm run dev` ile arayüzü başlatın.
Tarayıcıda [VisionLog](http://127.0.0.1:5173) adresini açın.

Vite, API isteklerini `http://127.0.0.1:8000` adresine yönlendirir.
Giriş için API ve PostgreSQL, analiz için ayrıca worker çalışmalıdır.
Ayrıntılar için [kurulum rehberine](../docs/setup.md) bakın.

- `npm test` bölge doğrulama ve API istek testlerini çalıştırır.
- `npm run build` arayüzü derler.

## Arayüz kaynakları

- [App.vue](src/App.vue) oturumu kontrol eder, analizi başlatır, durumunu
  takip eder ve olay inceleme bileşenlerini gösterir.
- Zeynep Baykan'ın [VideoZoneSetup.vue](src/components/VideoZoneSetup.vue)
  bileşeni MP4 seçimi, önizleme, yükleme ve bölge çizme, temizleme ve kaydetme
  işlemlerini yönetir.
- Fuat Efe Özdemir'in [EventList.vue](src/components/EventList.vue) ve
  [EventEvidencePanel.vue](src/components/EventEvidencePanel.vue) bileşenleri
  olayları listeler ve kanıt görüntüsü üzerinden inceleme yapılmasını sağlar.
- [api.js](src/services/api.js) video, bölge ve analiz isteklerini,
  [authApi.js](src/services/authApi.js) oturum işlemlerini,
  [eventsApi.js](src/services/eventsApi.js) ise olay, kanıt, analiz karesi ve
  değerlendirme isteklerini yönetir.

## Deneme verileri

Önce [veri sözleşmesine](../docs/contracts.md) uygun örnek verilerle çalışılabilir. Örnek
veriler gerçek analiz sonucu gibi gösterilmez. Ders prototipi kayıtlı MP4
videolarını işler; canlı kamera bağlantısı bu aşamanın parçası değildir.
