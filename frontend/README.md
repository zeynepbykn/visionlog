# Frontend — ekip görevleri

`feat/first-flow-wiring` dalında MP4 yükleme, bölge kaydı, analiz başlatma/durum
sorgulama ve olay/kanıt ekranı aynı ana ekrana bağlanır. Backend API ve yerel
PostgreSQL sahte karelerle test edildi; tarayıcı ve izinli MP4 ile uçtan uca kontrol
henüz yapılmamıştır. Olay inceleme kararları
sunucuya kaydedilmediği için ilgili düğmeler pasiftir.
Raporda Node.js 22.18 planlanmıştır; kurulum bu sürümle doğrulanmalıdır.

Node hazır olduğunda bu klasörde `npm install`, ardından `npm run dev` çalıştırılır.
`npm run build` derleme kontrolüdür. Yeni başlangıç projesi oluşturmayın.
`npm test` bölge doğrulaması ve API istek biçimi için arayüz testlerini çalıştırır.
Kilit dosyası bulunan entegrasyon dalında `npm ci` kullanın.
`node_modules` ve `dist` Git'e eklenmez.
Geliştirmede Vite proxy backend'e yönlendirir; üretim dağıtımı ayrıca tasarlanır.

## İlk akış ekranları

- MP4 seçimi, önizleme ve çokgen bölge çizme/temizleme — Zeynep Baykan.
- Video yükleme, bölge kaydı, analiz başlatma ve durum sorgusu — arayüz/API bağlantısı.
- Olay listesi ve kanıt görüntüsüyle inceleme — Fuat Efe Özdemir'in bileşenleri.

Önce `docs/contracts.md` ile uyumlu örnek verilerle çalışılabilir. Örnek
veriler gerçek analiz sonucu gibi gösterilmez. Ders prototipi kayıtlı MP4
videolarını işler; canlı kamera bağlantısı bu aşamanın parçası değildir.
