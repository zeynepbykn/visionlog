# Geliştirme düzeni

Günlük geliştirmeler `develop` dalında yapılır. `main` teslim edilecek kararlı
sürümü içerir. Sürüm hazır olduğunda GitHub'da `develop` dalından `main`
dalına bir pull request açın. Açıklamada değişiklikleri, nasıl test
edildiklerini ve bilinen eksikleri belirtin.

## Commit öncesi

1. İlgili testleri çalıştırın veya değişikliği uygulamada kontrol edin.
2. CLion'daki Commit penceresinde dosya farklarını inceleyin. Her commit
   için yalnızca o değişiklikle ilgili dosyaları seçin.
3. Kısa bir İngilizce mesaj yazın. Örnek: `fix(frontend): disable analysis after zone changes`.

## API ve veri biçimleri

Vue arayüzü PostgreSQL'e FastAPI üzerinden erişir. API veya ortak veri
biçimi değiştiğinde veriyi üreten ve kullanan kodla birlikte
[veri sözleşmesindeki](docs/contracts.md) örnekleri de güncelleyin.

## Depo dışında tutulacak dosyalar

Videoları, veri kümelerini, model ağırlıklarını, `.env`, `.venv` ve
`node_modules` dosya ve klasörlerini depoya eklemeyin. API anahtarlarını
ve parolaları koda veya belgelere yazmayın. Yanlışlıkla yayımlanan bir
anahtarı sağlayıcı üzerinden iptal edip yenileyin.
