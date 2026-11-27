# Frontend — ekip görevleri

Minimal Vue/Vite başlangıcı `main`de yalnızca backend sağlık kontrolünü gösterir.
Yerel MP4 önizleme ve bölge çizme ekranı Zeynep'in ayrı dalındadır; video
sunucuya yüklenmez. Bölge kaydetme ve olay ekranları henüz bağlanmamıştır.
Raporda Node.js 22.18 planlanmıştır; kurulum bu sürümle doğrulanmalıdır.

Node hazır olduğunda bu klasörde `npm install`, ardından `npm run dev` çalıştırılır.
`npm run build` derleme kontrolüdür. Yeni başlangıç projesi oluşturmayın.
Zeynep'in dalındaki `package-lock.json` `main`e alındıktan sonra `npm ci`
kullanın; bu sırada oluşan ayrı kilit dosyasını `main`e göndermeyin.
`node_modules` ve `dist` Git'e eklenmez.
Geliştirmede Vite proxy backend'e yönlendirir; üretim dağıtımı ayrıca tasarlanır.

## Planlanan prototip ekranları

- MP4 seçimi, yerel önizleme ve çokgen bölge çizme/temizleme — Zeynep Baykan'ın dalında.
- Video yükleme ve bölge kaydetme API bağlantıları — Sude Özbay ile birlikte.
- Analiz başlatma, durum sorgulama ve arayüzün API bağlantıları — Sude Özbay.
- Olay listesi ve kanıt görüntüsüyle inceleme — Fuat Efe Özdemir.

Önce `docs/contracts.md` ile uyumlu örnek verilerle çalışılabilir. Örnek
veriler gerçek analiz sonucu gibi gösterilmez. Ders prototipi kayıtlı MP4
videolarını işler; canlı kamera bağlantısı bu aşamanın parçası değildir.
