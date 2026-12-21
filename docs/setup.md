# Windows'ta yerel kurulum

Python (önerilen sürüm 3.12), Node.js 22.12 veya üzeri ve PostgreSQL
gerekir. Komutları PowerShell'de proje kökünden çalıştırın.

## 1. Bağımlılıkları kurun

Mevcut bir `.venv` varsa ilk komutu atlayın. Görüntü işleme paketleri
video analizi için gereklidir ve büyük dosyalar indirebilir.

~~~powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements-vision.txt
npm --prefix frontend ci
~~~

## 2. PostgreSQL bağlantısını hazırlayın

**Yeni kurulumda** pgAdmin üzerinden giriş yetkisi ve parolası olan
`visionlog_user` rolünü oluşturun. Sahibi bu rol olan `visionlog_dev`
veritabanını oluşturun. Tabloları uygulama kullanıcısıyla kurun.

~~~powershell
psql -h localhost -U visionlog_user -d visionlog_dev -v ON_ERROR_STOP=1 -f backend/app/db/schema.sql
~~~

**Mevcut kurulumda** yeni veritabanı oluşturmayın. Eski bir şema
kullanıyorsanız [geçiş dosyalarından](../backend/app/db/migrations)
yalnızca eksik olanları numara sırasıyla aynı veritabanına uygulayın.
Yeni kurulumda bu adımı atlayın.

005 geçişini uygulamadan önce API ve worker'ı durdurun ve veritabanı
yedekleyin. Geçiş, eski tek işletmeli kurulumun video ve işletme hesaplarını
`Yerel işletme` kaydına bağlar. Başka işletme kimliği veya etkin analiz
varsa değişiklik yapmadan durur. Geçişten sonra API ve worker'ı yeniden
başlatın.

`backend/.env` yoksa [örnek ayarları](../backend/.env.example) aynı
klasöre `.env` adıyla kopyalayın. `DATABASE_URL` değerini yerel bağlantı
bilgilerinizle güncelleyin. `.env` dosyasını paylaşmayın.
`STORAGE_DIR=storage` ayarıyla API ve analiz işlemi proje kökündeki
aynı `storage` klasörünü kullanır.

## 3. İlk kullanıcıyı oluşturun

Giriş hesabınız varsa bu adımı atlayın. Aşağıdaki komut video yükleyip
analiz başlatabilen bir yönetici hesabı oluşturur. Terminal istediğinde
en az 12 karakterlik bir parola girin ve tekrarlayın.

~~~powershell
.\.venv\Scripts\python.exe backend\scripts\create_user.py --email kisi@visionlog.local --name "Ad Soyad" --role business_admin
~~~

## 4. Uygulamayı başlatın

Her komut bloğunu proje kökünde açtığınız ayrı bir terminalde çalıştırın.
Uygulamayı kullanırken üç terminali de açık tutun.

**Terminal 1 — API**

~~~powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --env-file backend/.env --host 127.0.0.1 --port 8000
~~~

**Terminal 2 — Video analizi (worker)**

~~~powershell
Set-Location backend
..\.venv\Scripts\python.exe -m app.worker.runner
~~~

**Terminal 3 — Web arayüzü**

~~~powershell
npm --prefix frontend run dev
~~~

[VisionLog'u açın](http://127.0.0.1:5173) ve oluşturduğunuz hesapla giriş
yapın. Kullanım izniniz olan kısa bir MP4 yükleyin, bir bölge çizip
kaydedin ve analizi başlatın.

- Giriş ekranı sunucuya ulaşamıyorsa [API durumunu](http://127.0.0.1:8000/health)
  kontrol edin. Bu adres veritabanı bağlantısını doğrulamaz.
- Analiz **Sırada** kalırsa ikinci terminalde worker'ın çalıştığını kontrol edin.
  İlk analizde `yolov8n.pt` modelini indirmek için internet bağlantısı gerekebilir.

## İsteğe bağlı kontroller

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r backend\requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -c backend\pytest.ini backend\tests
npm --prefix frontend test
npm --prefix frontend run build
~~~
