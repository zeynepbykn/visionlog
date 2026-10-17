# Frontend — kişi 5

Minimal Vue/Vite başlangıcı hazırdır. Yalnızca backend sağlık kontrolü yapar;
analiz ekranı henüz yoktur. Node.js 22.12+ gereklidir. Bu bilgisayarda bulunan
Node.js 18 ile frontend kurulumu/build doğrulaması yapılmamıştır.

Uygun Node sürümünde bu klasörde `npm install`, ardından `npm run dev` çalışır.
Yeni başlangıç projesi oluşturmayın. İlk kurulumun oluşturduğu package-lock.json
Git'e eklenir, sonraki kurulumlarda `npm ci` kullanılır. node_modules eklenmez.
Geliştirmede Vite proxy backend'e yönlendirir; üretim dağıtımı ayrıca tasarlanır.

## Fizibilite ekranı

- MP4 yükleme ve ilk kare önizlemesi.
- Çokgen yasak bölge çizme/temizleme.
- Analiz başlatma ve durum gösterimi.
- Son olaylar ve kanıt görüntüsü.

Önce docs/contracts.md ile uyumlu örnek verilerle ilerlenebilir. Örnek verileri
gerçek analiz sonucu gibi göstermeyin. Fizibilitede webcam bağlantısı yoktur.
