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

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements-dev.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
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
Veritabanı bağlantısı ve `schema.sql` ilk olarak Sude'nin dalına eklenmiştir;
`main`e alınana ve yerel kurulumda denenene kadar ortak çalışan altyapı olarak
kabul edilmez. Tablo değişiklikleri ve API alanları `docs/contracts.md` ile
birlikte gözden geçirilmelidir.

## Frontend

Node.js 22.18 hazır olduğunda depo kökündeki PowerShell terminalinden:

```powershell
Set-Location frontend
npm install
npm run dev
```

Adres: http://127.0.0.1:5173. `main`de henüz `package-lock.json` yoktur;
Zeynep'in dalında bulunur. Kilit dosyası `main`e alındıktan sonraki kurulumlarda
`npm ci` kullanılır. Bu arada yerel kurulumun ürettiği ayrı kilit dosyasını
`main`e göndermeyin. Derleme kontrolü `npm run build` ile yapılır.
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
