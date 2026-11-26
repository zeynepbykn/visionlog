# Frontend — ekip görevleri

Minimal Vue/Vite başlangıcı hazırdır. Backend sağlık kontrolünün yanında yerel
MP4 önizleme ve bölge köşesi çizme ekranı bulunur. Video sunucuya yüklenmez;
bölge kaydetme ve olay ekranları henüz bağlanmamıştır. Raporda
Node.js 22.18 planlanmıştır; kurulum ve derleme bu sürümle doğrulanmalıdır.

Node hazır olduğunda bu klasörde `npm install`, ardından `npm run dev` çalıştırılır.
Yeni başlangıç projesi oluşturmayın. İlk kurulumun oluşturduğu package-lock.json
Git'e eklenir, sonraki kurulumlarda `npm ci` kullanılır. node_modules eklenmez.
Geliştirmede Vite proxy backend'e yönlendirir; üretim dağıtımı ayrıca tasarlanır.

## Planlanan prototip ekranları

- MP4 seçimi, yerel önizleme ve çokgen bölge çizme/temizleme — Zeynep Baykan.
- Video yükleme ve bölge kaydetme API bağlantıları — Sude Özbay ile birlikte.
- Analiz başlatma, durum sorgulama ve arayüzün API bağlantıları — Sude Özbay.
- Olay listesi ve kanıt görüntüsüyle inceleme — Fuat Efe Özdemir.

Önce `docs/contracts.md` ile uyumlu örnek verilerle çalışılabilir. Örnek
veriler gerçek analiz sonucu gibi gösterilmez. Ders prototipi kayıtlı MP4
videolarını işler; canlı kamera bağlantısı bu aşamanın parçası değildir.
