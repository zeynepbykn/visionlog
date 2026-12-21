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

## İlk akış ekranları

- MP4 seçimi, önizleme ve çokgen bölge çizme/temizleme — Zeynep Baykan.
- Video yükleme, bölge kaydı, analiz başlatma ve durum sorgusu — arayüz/API bağlantısı.
- Olay listesi ve kanıt görüntüsüyle inceleme — Fuat Efe Özdemir'in bileşenleri.

Önce [veri sözleşmesine](../docs/contracts.md) uygun örnek verilerle çalışılabilir. Örnek
veriler gerçek analiz sonucu gibi gösterilmez. Ders prototipi kayıtlı MP4
videolarını işler; canlı kamera bağlantısı bu aşamanın parçası değildir.
