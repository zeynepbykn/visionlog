# Ekip çalışma düzeni

Görevler ve ortak kararlar `docs/tasks.md` ile ilgili `docs/` notlarında takip
edilir. Veri alanlarının adları, koordinat ve zaman birimleri ile API istekleri
`docs/contracts.md` içindedir; yeni modül yazmadan önce bu dosya okunur.
Genel ilerleme ve modüllerin bağlantıları haftada bir toplantıda değerlendirilir.
Bu projede görev takibi için GitHub Issues kullanılmaz.

1. Mevcut değişiklikleri `git status` ile kontrol edin; kaydedilmemiş işi silmeyin.
2. **Yeni dal açılacaksa** temiz çalışma alanında güncel `main` üzerinden başlayın:
   `git switch main`, `git pull --ff-only origin main`, ardından göreve özel
   `git switch -c feat/video-reader` gibi bir dal açın. Var olan dalda devam
   ediyorsanız yeni dal açmayın; önce `git fetch origin` ile güncel `main`i
   karşılaştırın. Kaydedilmemiş değişiklikler varken dal değiştirmeyin.
3. Kendi modülünüzde çalışın. Ortak veri biçimi, API veya bağımlılık değişecekse
   ilgili ekip üyeleriyle anlaşın; üretici ve tüketici kodu ile
   `docs/contracts.md` örneklerini birlikte güncelleyin. Bir dalda yazılan
   kodu `main`de çalışıyor gibi anlatmayın.
4. İlgili test veya elle kontrol adımını çalıştırın. `git diff` ve `git status`
   ile değişiklikleri gözden geçirip yalnızca ilgili dosyaları `git add` ile seçin.
5. Kod değişikliklerini commit edip kendi dalınızı GitHub'a gönderin. Pull
   Request'i bir ekip üyesi inceledikten sonra ortak çalışan sürümü koruyarak
   `main` ile birleştirin. Ekipçe kararlaştırılmış yalnızca Markdown düzeltmeleri,
   güncel `main` üzerinde kontrol edilip doğrudan `main`e gönderilebilir.

Doğrudan `main` üzerinde günlük geliştirme veya force push yapmayın. Çatışmayı
ilgili dosyaları değiştiren üyeler birlikte çözsün. Video, veri kümesi, model
ağırlığı, `.env`, `.venv` ve `node_modules` Git'e gönderilmez. API anahtarı
ve gerçek şifreler kodda veya dokümanda tutulmaz; yanlışlıkla yayımlanan
anahtar yalnızca silinmekle bırakılmaz, sağlayıcısında iptal edilip yenilenir.

## Pull Request açıklaması

- Ne değişti ve hangi görevle ilgili?
- Nasıl çalıştırılıp kontrol edilir?
- Örnek/sahte veri kullanıldı mı; bilinen eksik nedir?
- Ortak veri biçimi, API veya veritabanı değişti mi?

Frontend doğrudan PostgreSQL'e bağlanmaz: Vue → FastAPI → PostgreSQL.
API değişiklikleri `docs/contracts.md` ile birlikte güncellenir.
