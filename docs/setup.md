# Yerel kurulum

## Mevcut başlangıç

Başlangıç iskeleti Python 3.12 ile hazırlanmıştır. Herkes ayrı `.venv` kullanır.
API sağlık kontrolü ve minimal Vue başlangıcı vardır; analiz henüz yoktur. Aşağıdaki komutlar
depo kökünden başlar:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements-dev.txt
cd backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Kontrol: http://127.0.0.1:8000/health

API belgeleri: http://127.0.0.1:8000/docs

Başka terminalde, depo kökünden:

```bash
source .venv/bin/activate
cd backend
python -m pytest
```

Bu bilgisayarda ROS ortam değişkenleri pytest'e ilgisiz eklentiler taşıyabiliyor.
ROS kaynaklı import hatası görülürse, yalnızca bu komut için yalıtılmış test:

```bash
env -u PYTHONPATH PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest
```

Bu işlem ROS kurulumunu veya shell ayarlarınızı değiştirmez.

Görüntü işleme sorumluları gerekirse depo kökünde ayrıca kurar:

```bash
python -m pip install -r backend/requirements-vision.txt
```

Bu kurulum büyük bağımlılıklar indirebilir; CUDA/PyTorch uygunluğu ayrı kontrol
edilmelidir. Her ekip üyesinin model paketlerini kurması şart değildir.

## PostgreSQL ve ayarlar — henüz entegrasyon yok

Backend sorumlusu ayrı `visionlog_dev` veritabanı ve sınırlı bir uygulama
kullanıcısı hazırlayacak; başka dersin veritabanı değiştirilmemeli.
VS Code'da backend/.env.example dosyasını backend/.env adıyla kopyalayıp
kendi yerel bilgilerinizi girin. .env okuma ve DB bağlantısı henüz uygulanmadı.
Tablo değişiklikleri sürümlü migration ile paylaşılmalı; elle yapılan ve
belgelenmeyen SQL değişiklikleri ortak çalışma yöntemi olmamalı.

## Frontend

Node.js 22.12+ gerekir. Bu bilgisayardaki Node.js 18 sürümü otomatik değiştirilmedi.
Uygun Node sürümü hazır olduğunda depo kökünden:

```bash
cd frontend
npm install
npm run dev
```

Adres: http://127.0.0.1:5173. Backend açıkken bağlantı kontrolü denenebilir.
İlk kurulumda oluşan package-lock.json paylaşılmalı; ekipte devam eden kurulumlar
`npm ci` ile yapılmalı. Geliştirmede Vite /health ve /api isteklerini backend'e
aktarır. Üretim dağıtımı/CORS ayrı yapılandırılacak.

## Veri ve çalışma dosyaları

Depo kökündeki storage/, datasets/, artifacts/ ve runs/ yerel dizinlerdir.
Gerektiğinde kod veya kurulum sırasında oluşturulur. Veri paylaşımı için
izinli ortak kaynak kullanın; kaynak ve sürümleri docs/data.md'ye kaydedin.

İlk başarılı entegrasyonda kesin paket sürümleri ve demo bilgisayarının
özellikleri kaydedilmeli. Bu başlangıçtaki sürüm aralıkları doğrulanmış kilit
dosyası değildir.
