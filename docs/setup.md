# Windows PowerShell ile yerel kurulum

Komutlar `visionlog` depo kökündeki PowerShell terminalinden çalıştırılır.
Raporda geliştirme için Python 3.12 ve Node.js 22.18 planlanmıştır. Önce
sürümleri kontrol edin:

```powershell
py -3.12 --version
node --version
npm --version
```

Komut bulunamıyorsa ilgili sürüm kurulmadan sonraki kuruluma geçmeyin.
Bilgisayarınızdaki mevcut `.venv` farklı bir Python sürümüyle oluşturulmuş
olabilir; sürümünü kontrol etmeden Python 3.12 ortamı saymayın ve otomatik
silmeyin. Aşağıdaki sanal ortam oluşturma adımı, `.venv` bulunmayan yeni bir
çalışma kopyası içindir.

## Backend

API'yi başlatmadan önce aşağıdaki PostgreSQL bölümüne göre `backend/.env`
dosyasını hazırlayın. `--reload` alt sürecinin aynı ayarları kullanması için
komutta `--env-file backend/.env` açıkça verilir.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements-dev.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --env-file backend/.env --host 127.0.0.1 --port 8000
```

API sağlık kontrolü: http://127.0.0.1:8000/health

API belgeleri: http://127.0.0.1:8000/docs

Testleri ayrı bir PowerShell terminalinde, yine depo kökünden çalıştırın:

```powershell
.\.venv\Scripts\python.exe -m pytest -c backend\pytest.ini backend\tests
```

Görüntü işleme paketleri yalnızca bu modüllerde çalışan üyeler tarafından
gerektiğinde kurulacaktır:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend\requirements-vision.txt
```

Model paketleri büyük bağımlılıklar indirebilir. PyTorch/CUDA uyumu
kullanılacak bilgisayarda ayrıca kontrol edilmelidir. Geometri modülünü
denemek için görüntü işleme paketleri gerekmez.

## PostgreSQL ve yerel ayarlar

Sude, geliştirme için ayrı `visionlog_dev` veritabanını ve sınırlı yetkili
uygulama kullanıcısını hazırlayacaktır. `backend/.env.example` yalnızca
örnektir; gerçek bilgiler `backend/.env` içinde tutulur ve Git'e eklenmez.
Veritabanı bağlantısı ve `schema.sql` entegrasyon dalındadır. `backend/.env`
dosyasını yerel olarak hazırlayıp `schema.sql` tablolarını geliştirme veritabanına
uyguladıktan sonra API'yi depo kökünden bir terminalde başlatın:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --env-file backend/.env --host 127.0.0.1 --port 8000
```

Worker'ı ikinci terminalde depo kökünden başlatın:

```powershell
Set-Location backend
..\.venv\Scripts\python.exe -m app.worker.runner
```

Worker terminalini `backend` klasöründen başlatın. Tek sıradaki işi denemek için
`..\.venv\Scripts\python.exe -m app.worker.runner --once` kullanılabilir.
`STORAGE_DIR=storage` değeri depo kökündeki `storage/` dizinine çözülür; API ve
worker aynı dizini kullanır. Yerel veritabanında sahte kişi kareleriyle olay
ve kanıt akışı, sentetik MP4 ile gerçek modelin olaysız analiz tamamlaması
test edildi. Gerçek kişi/ihlal klibi ve tarayıcı akışı henüz denenmedi.

## Frontend

Mevcut `visionlog_dev` veritabanına kullanıcı tablolarını bir kez ekleyin:

```powershell
Set-Location backend
psql -U postgres -d visionlog_dev -f app/db/migrations/003_user_login.sql
..\.venv\Scripts\python.exe scripts/create_user.py --email kisi@visionlog.local --name "Ad Soyad" --role business_admin
```

Yeni kullanıcı komutunda parola terminalde gizli olarak istenir. Tamamen yeni
veritabanında `app/db/schema.sql` kullanıldıysa ayrıca geçiş çalıştırmaya gerek yoktur.
Giriş ekranı ve API aynı yerel veritabanına bağlanır. Gerçek fabrika verileri için
işletme bazında veri ayrımı ve ek erişim denetimleri tamamlanmalıdır.

Node.js 22.18 hazır olduğunda depo kökündeki PowerShell terminalinden:

```powershell
Set-Location frontend
npm install
npm run dev
```

Adres: http://127.0.0.1:5173. Entegrasyon dalında kilit dosyası vardır;
kurulumda `npm ci` kullanılır. Derleme kontrolü `npm run build` ile yapılır.
`node_modules` ve `dist` Git'e eklenmez. Vite geliştirme ortamında `/health`
ve `/api` isteklerini yerel FastAPI sunucusuna yönlendirir. API ve arayüz için
ayrı terminaller gerekir.

## Veri ve çalışma dosyaları

`storage/`, `datasets/`, `artifacts/` ve `runs/` gerektiğinde yerel olarak
oluşturulur; Git'e eklenmez. Yalnızca kullanımına izin verilen video ve veri
kaynakları kullanılır; kaynak ve test ayrımı `docs/data.md` içinde kaydedilir.
İlk başarılı entegrasyonda kesin paket sürümleri ve demo bilgisayarının
özellikleri not edilir. Gereksinim dosyalarındaki aralıklar doğrulanmış kilit
sürümleri değildir.
